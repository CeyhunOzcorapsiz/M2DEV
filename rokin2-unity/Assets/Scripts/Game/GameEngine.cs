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
        private INetworkClient _network;
        private readonly Func<INetworkClient> _gameNetworkFactory;
        private string _host = "127.0.0.1", _username = string.Empty;
        private int _gamePort = 11011;
        private Uri? _gameGateway;
        private uint _loginKey;
        private bool _gameConnection;
        private bool _enterSent;
        public GameState State { get; private set; } = GameState.Disconnected;
        public EntityManager Entities { get; }
        public CombatSystem Combat { get; }
        public InventoryController Inventory { get; }
        public DungeonFlowController DungeonFlow { get; }

        public SimplePlayerData[] AccountCharacters { get; private set; } = new SimplePlayerData[AuthConstants.PlayerPerAccount];
        public byte SelectedCharacterIndex { get; private set; } = 0;

        public event Action<GameState>? OnStateChanged;
        public event Action<string>? OnLoginFailed;
        public event Action? OnCharacterListReceived;

        public GameEngine(INetworkClient network, Func<INetworkClient>? gameNetworkFactory = null)
        {
            _network = network;
            _gameNetworkFactory = gameNetworkFactory ?? (() => network is WebSocketNetworkClient ? new WebSocketNetworkClient() : new TcpNetworkClient());
            Entities = new EntityManager();
            Combat = new CombatSystem(_network);
            Inventory = new InventoryController(_network);
            DungeonFlow = new DungeonFlowController(_network);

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

        public async Task ConnectAsync(string host, int port = 11000)
        {
            _host = host;
            _gameConnection = false;
            _gameGateway = null;
            _loginKey = 0;
            SetState(GameState.Connecting);
            await _network.ConnectAsync(host, port);
        }

        public void SetGamePort(int port) { if (port < 1 || port > 65535) throw new ArgumentOutOfRangeException(nameof(port)); _gamePort = port; }
        public async Task ConnectGatewayAsync(Uri authEndpoint, Uri gameEndpoint) {
            if (!(_network is WebSocketNetworkClient ws)) throw new InvalidOperationException("WebSocket transport required");
            WebSocketNetworkClient.ValidateEndpoint(authEndpoint); WebSocketNetworkClient.ValidateEndpoint(gameEndpoint);
            _gameGateway = gameEndpoint; _gameConnection = false; _loginKey = 0;
            SetState(GameState.Connecting); await ws.ConnectToUriAsync(authEndpoint);
        }

        private void HandleConnected()
        {
            if (_gameConnection) {
                SetState(GameState.LoggingIn);
                var login = CGLogin2Packet.Create(_username, _loginKey);
                _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.Login2, in login));
                return;
            }
            SetState(GameState.Connected);
        }

        private void HandleDisconnected(string reason)
        {
            SetState(GameState.Disconnected);
            Entities.Clear();
            Combat.ResetCombatStats();
            Inventory.Clear();
            DungeonFlow.ClearDungeonState();
            Array.Clear(AccountCharacters, 0, AccountCharacters.Length);
            _loginKey = 0;
        }

        public void Login(string username, string password)
        {
            if (State != GameState.Connected)
                return;

            SetState(GameState.LoggingIn);
            _username = username; // Password is only used to build this encrypted request, never retained.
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

            _enterSent = false; // Wait for server PHASE_LOADING before EnterGame.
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
                // Do not fabricate a character-select phase while the server is still in GAME.
                _network.Disconnect("Relog requires a new authenticated session");
            }
        }

        private async Task ConnectGameAsync(uint key) {
            var old = _network;
            old.OnConnected -= HandleConnected; old.OnDisconnected -= HandleDisconnected; old.OnPacketReceived -= HandlePacket;
            old.Dispose();
            _network = _gameNetworkFactory();
            _network.OnConnected += HandleConnected; _network.OnDisconnected += HandleDisconnected; _network.OnPacketReceived += HandlePacket;
            Combat.BindNetwork(_network); Inventory.BindNetwork(_network);
            _loginKey = key; _gameConnection = true; SetState(GameState.Connecting);
            try {
                if (_gameGateway != null && _network is WebSocketNetworkClient ws) await ws.ConnectToUriAsync(_gameGateway);
                else await _network.ConnectAsync(_host, _gamePort);
            } catch { HandleDisconnected("Game connection failed"); OnLoginFailed?.Invoke("Game connection failed"); }
        }

        private void HandlePacket(ushort header, ReadOnlyMemory<byte> payload)
        {
            ReadOnlySpan<byte> span = payload.Span;

            switch (header)
            {
                case GCHeaders.DungeonFlow:
                    if(span.Length==15 && PacketFraming.TryDeserializeStruct<GCDungeonHudPacket>(span,out var hud))
                        DungeonFlow.HandleHudPacket(hud);
                    break;
                case GCHeaders.AuthSuccess:
                    if (!_gameConnection && State == GameState.LoggingIn && span.Length == 9 && span[8] == 1) {
                        uint key = System.Buffers.Binary.BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(4,4));
                        if (key == 0) { _network.Disconnect("Invalid login key"); return; }
                        _ = ConnectGameAsync(key);
                    } else { _network.Disconnect("Authentication rejected"); OnLoginFailed?.Invoke("Authentication rejected"); }
                    break;
                case GCHeaders.Phase:
                    if (span.Length != 5) break;
                    if (span[4] == 4 && State == GameState.EnteringGame && !_enterSent) {
                        _enterSent = true; var enter = CGEnterGamePacket.Create();
                        _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.EnterGame, in enter));
                    }
                    if (span[4] == 5 && State == GameState.EnteringGame) SetState(GameState.InGame);
                    break;
                case GCHeaders.MainCharacter:
                    if (span.Length >= 8) Entities.SetLocalPlayer(System.Buffers.Binary.BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(4,4)));
                    break;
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
