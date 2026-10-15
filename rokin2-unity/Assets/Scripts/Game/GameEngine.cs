using System;
using System.Threading.Tasks;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public enum GameState
    {
        Disconnected,
        Connecting,
        Connected,
        LoggingIn,
        CharacterSelect,
        EnteringGame,
        InGame
    }

    public class GameEngine
    {
        private readonly INetworkClient _network;
        public GameState State { get; private set; } = GameState.Disconnected;
        public EntityManager Entities { get; }
        public CombatSystem Combat { get; }
        public InventoryController Inventory { get; }

        public SimplePlayerData[] AccountCharacters { get; private set; } = new SimplePlayerData[AuthConstants.PlayerPerAccount];
        public byte SelectedCharacterIndex { get; private set; } = 0;

        public event Action<GameState>? OnStateChanged;
        public event Action<string>? OnLoginFailed;
        public event Action? OnCharacterListReceived;

        public GameEngine(INetworkClient network)
        {
            _network = network;
            Entities = new EntityManager();
            Combat = new CombatSystem(_network);
            Inventory = new InventoryController(_network);

            _network.OnConnected += HandleConnected;
            _network.OnDisconnected += HandleDisconnected;
            _network.OnPacketReceived += HandlePacket;
        }

        private void SetState(GameState newState)
        {
            if (State != newState)
            {
                State = newState;
                OnStateChanged?.Invoke(State);
            }
        }

        public async Task ConnectAsync(string host, int port)
        {
            SetState(GameState.Connecting);
            await _network.ConnectAsync(host, port);
        }

        private void HandleConnected()
        {
            SetState(GameState.Connected);
        }

        private void HandleDisconnected(string reason)
        {
            SetState(GameState.Disconnected);
            Entities.Clear();
            Combat.ResetCombatStats();
            Inventory.Clear();
        }

        public void Login(string username, string password)
        {
            if (State != GameState.Connected)
                return;

            SetState(GameState.LoggingIn);
            var req = CGLogin3Packet.Create(username, password);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.Login3, in req);
            _network.SendRaw(raw);
        }

        public void SelectCharacter(byte index)
        {
            if (State != GameState.CharacterSelect || index >= AuthConstants.PlayerPerAccount)
                return;

            SelectedCharacterIndex = index;
            SetState(GameState.EnteringGame);

            var req = CGPlayerSelectPacket.Create(index);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.CharacterSelect, in req);
            _network.SendRaw(raw);

            // Send EnterGame
            var enterReq = CGEnterGamePacket.Create();
            byte[] enterRaw = PacketFraming.SerializeStruct(CGHeaders.EnterGame, in enterReq);
            _network.SendRaw(enterRaw);
        }

        public void SendMove(MoveFuncType func, byte rot, int x, int y, uint time = 0)
        {
            if (State != GameState.InGame)
                return;

            var req = CGMovePacket.Create(func, rot, x, y, time);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.Move, in req);
            _network.SendRaw(raw);
        }

        public void Relog()
        {
            if (State == GameState.InGame)
            {
                // Clear in-game entities and revert to character select
                Entities.Clear();
                Combat.ResetCombatStats();
                Inventory.Clear();
                SetState(GameState.CharacterSelect);
            }
        }

        private void HandlePacket(ushort header, ReadOnlyMemory<byte> payload)
        {
            ReadOnlySpan<byte> span = payload.Span;

            switch (header)
            {
                case GCHeaders.LoginSuccess3:
                case GCHeaders.LoginSuccess4:
                    if (PacketFraming.TryDeserializeStruct<GCLoginSuccessPacket>(span, out var success))
                    {
                        AccountCharacters[0] = success.Player0;
                        AccountCharacters[1] = success.Player1;
                        AccountCharacters[2] = success.Player2;
                        AccountCharacters[3] = success.Player3;
                        SetState(GameState.CharacterSelect);
                        OnCharacterListReceived?.Invoke();
                    }
                    break;

                case GCHeaders.LoginFailure:
                    if (PacketFraming.TryDeserializeStruct<GCLoginFailurePacket>(span, out var failure))
                    {
                        SetState(GameState.Connected);
                        OnLoginFailed?.Invoke(failure.GetStatus());
                    }
                    break;

                case GCHeaders.CharacterAdd:
                case GCHeaders.CharacterAdd2:
                    if (PacketFraming.TryDeserializeStruct<GCCharacterAddPacket>(span, out var add))
                    {
                        Entities.AddOrUpdate(add);
                        if (State == GameState.EnteringGame)
                        {
                            SetState(GameState.InGame);
                        }
                    }
                    break;

                case GCHeaders.CharAdditionalInfo:
                    if (PacketFraming.TryDeserializeStruct<GCCharacterAdditionalInfoPacket>(span, out var info))
                    {
                        Entities.UpdateInfo(info);
                    }
                    break;

                case GCHeaders.CharacterDel:
                    if (PacketFraming.TryDeserializeStruct<GCCharacterDeletePacket>(span, out var del))
                    {
                        Entities.Remove(del.VID);
                    }
                    break;

                case GCHeaders.DamageInfo:
                    if (PacketFraming.TryDeserializeStruct<GCDamageInfoPacket>(span, out var dmg))
                    {
                        Combat.HandleDamageInfo(dmg);
                    }
                    break;

                case GCHeaders.Dead:
                    if (PacketFraming.TryDeserializeStruct<GCDeadPacket>(span, out var dead))
                    {
                        Combat.HandleDead(dead);
                    }
                    break;

                case GCHeaders.ItemSet:
                    if (PacketFraming.TryDeserializeStruct<GCItemSetPacket>(span, out var itemSet))
                    {
                        Inventory.HandleItemSet(itemSet);
                    }
                    break;

                case GCHeaders.ItemDel:
                    if (PacketFraming.TryDeserializeStruct<GCItemDelPacket>(span, out var itemDel))
                    {
                        Inventory.HandleItemDel(itemDel);
                    }
                    break;

                case GCHeaders.Ping:
                    // Reply with Pong
                    _network.Send(CGHeaders.Pong, ReadOnlySpan<byte>.Empty);
                    break;
            }
        }
    }
}
