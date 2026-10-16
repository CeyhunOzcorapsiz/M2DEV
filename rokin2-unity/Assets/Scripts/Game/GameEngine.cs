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

    public class GameEngine : IDisposable
    {
        private readonly INetworkClient _authNetwork;
        private INetworkClient _network;
        private readonly Func<INetworkClient> _gameNetworkFactory;
        private Action? _connected;
        private Action<string>? _disconnected;
        private Action<ushort, ReadOnlyMemory<byte>>? _packet;
        private long _sessionVersion;
        private bool _active, _disposed;
        private string _host = "127.0.0.1", _username = string.Empty;
        private int _gamePort = 11011;
        private Uri? _gameGateway;
        private uint _loginKey;
        private bool _gameConnection;
        private bool _enterSent;
        private bool _loadingPhase, _mainReceived;
        private string _clientVersion = string.Empty;
        private bool _versionSent;
        public GameState State { get; private set; } = GameState.Disconnected;
        public string LastDisconnectReason { get; private set; } = string.Empty;
        public EntityManager Entities { get; }
        public CombatSystem Combat { get; }
        public InventoryController Inventory { get; }
        public DungeonFlowController DungeonFlow { get; }
        public GroundLootController GroundLoot { get; }
        public ServerClock Clock { get; } = new ServerClock();
        public GCEmblemStatePacket? EmblemState { get; private set; }

        public SimplePlayerData[] AccountCharacters { get; private set; } = new SimplePlayerData[AuthConstants.PlayerPerAccount];
        public byte SelectedCharacterIndex { get; private set; } = 0;
        internal Task? GameConnectionAttempt { get; private set; }

        public event Action<GameState>? OnStateChanged;
        public event Action<string>? OnLoginFailed;
        public event Action? OnCharacterListReceived;
        public event Action<SealVaultResult>? OnSealVaultResult;
        public event Action<GCEmblemStatePacket>? OnEmblemState;

        public GameEngine(INetworkClient network, Func<INetworkClient>? gameNetworkFactory = null)
        {
            _authNetwork = _network = network ?? throw new ArgumentNullException(nameof(network));
            _gameNetworkFactory = gameNetworkFactory ?? (() => network is WebSocketNetworkClient ? new WebSocketNetworkClient() : new TcpNetworkClient());
            Entities = new EntityManager();
            Combat = new CombatSystem(_network, () => _active && _gameConnection && State == GameState.InGame);
            Inventory = new InventoryController(_network, () => _active && _gameConnection && State == GameState.InGame);
            DungeonFlow = new DungeonFlowController(_network);
            GroundLoot = new GroundLootController(_network, () => _active && _gameConnection && State == GameState.InGame);
        }

        // Call the engine on the Unity main thread. SecureNetworkClient delivers
        // events on the context captured by ConnectAsync. Fence queued callbacks
        // as well as late connect failures when a newer session has started.
        private void BindNetwork()
        {
            long version = _sessionVersion;
            _connected = () => { if (IsCurrent(version)) HandleConnected(); };
            _disconnected = reason => { if (IsCurrent(version)) HandleDisconnected(reason); };
            _packet = (header, payload) => { if (IsCurrent(version)) HandlePacket(header, payload); };
            _network.OnConnected += _connected;
            _network.OnDisconnected += _disconnected;
            _network.OnPacketReceived += _packet;
            Combat.BindNetwork(_network);
            Inventory.BindNetwork(_network);
            GroundLoot.BindNetwork(_network);
        }

        private bool IsCurrent(long version) => !_disposed && _active && version == _sessionVersion;

        private void RetireConnection()
        {
            _active = false;
            ++_sessionVersion;
            _network.OnConnected -= _connected;
            _network.OnDisconnected -= _disconnected;
            _network.OnPacketReceived -= _packet;
            _network.Disconnect("Session retired");
            if (!ReferenceEquals(_network, _authNetwork)) _network.Dispose();
            _network = _authNetwork;
            _connected = null; _disconnected = null; _packet = null;
            _loginKey = 0;
            Clock.Reset(); _versionSent = false;
        }

        private void ClearSessionData()
        {
            EmblemState = null;
            Entities.Clear();
            Combat.ResetCombatStats();
            Inventory.Clear();
            DungeonFlow.ClearDungeonState();
            GroundLoot.Clear();
            Array.Clear(AccountCharacters, 0, AccountCharacters.Length);
            SelectedCharacterIndex = 0;
            _enterSent = false;
            _loadingPhase = _mainReceived = false;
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
            if (_disposed) throw new ObjectDisposedException(nameof(GameEngine));
            if (string.IsNullOrWhiteSpace(host)) throw new ArgumentException("Expected an auth host", nameof(host));
            if (port < 1 || port > 65535) throw new ArgumentOutOfRangeException(nameof(port));
            RetireConnection();
            ClearSessionData();
            _network = _authNetwork;
            _host = host;
            _username = string.Empty;
            _gameConnection = false;
            _gameGateway = null;
            _active = true;
            LastDisconnectReason = string.Empty;
            BindNetwork();
            long version = _sessionVersion;
            SetState(GameState.Connecting);
            if (!IsCurrent(version)) return;
            try { await _network.ConnectAsync(host, port); }
            catch { if (IsCurrent(version)) HandleDisconnected("Auth connection failed"); throw; }
        }

        public void SetGamePort(int port) { if (port < 1 || port > 65535) throw new ArgumentOutOfRangeException(nameof(port)); _gamePort = port; }
        public void SetClientVersion(string version)
        {
            CGClientVersionPacket.Create(version); // Validate before any connection sends it.
            _clientVersion = version;
        }
        public async Task ConnectGatewayAsync(Uri authEndpoint, Uri gameEndpoint) {
            if (_disposed) throw new ObjectDisposedException(nameof(GameEngine));
            if (!(_authNetwork is WebSocketNetworkClient ws)) throw new InvalidOperationException("WebSocket transport required");
            WebSocketNetworkClient.ValidateEndpoint(authEndpoint); WebSocketNetworkClient.ValidateEndpoint(gameEndpoint);
            RetireConnection(); ClearSessionData(); _network = _authNetwork;
            _username = string.Empty; _gameGateway = gameEndpoint; _gameConnection = false;
            _active = true; LastDisconnectReason = string.Empty; BindNetwork(); long version = _sessionVersion;
            SetState(GameState.Connecting);
            if (!IsCurrent(version)) return;
            try { await ws.ConnectToUriAsync(authEndpoint); }
            catch { if (IsCurrent(version)) HandleDisconnected("Auth connection failed"); throw; }
        }

        private void HandleConnected()
        {
            if (State != GameState.Connecting) return;
            if (_gameConnection) {
                long version = _sessionVersion;
                var login = CGLogin2Packet.Create(_username, _loginKey);
                _loginKey = 0; // The key is only needed for this request, never for a retry/replay.
                SetState(GameState.LoggingIn);
                if (IsCurrent(version)) _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.Login2, in login));
                return;
            }
            SetState(GameState.Connected);
        }

        private void HandleDisconnected(string reason)
        {
            LastDisconnectReason = reason;
            RetireConnection();
            ClearSessionData();
            _username = string.Empty;
            SetState(GameState.Disconnected);
        }

        public void Disconnect() { if (!_disposed) HandleDisconnected("Client requested disconnect"); }

        public void Dispose()
        {
            if (_disposed) return;
            _disposed = true;
            HandleDisconnected("Client disposed");
            _authNetwork.Dispose();
        }

        public void Login(string username, string password)
        {
            if (!_active || State != GameState.Connected || _gameConnection)
                return;

            _username = username; // Password is only used to build this encrypted request, never retained.
            var req = CGLogin3Packet.Create(username, password);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.Login3, in req);
            long version = _sessionVersion;
            SetState(GameState.LoggingIn);
            try { if (IsCurrent(version)) _network.SendRaw(raw); }
            finally { Array.Clear(raw, 0, raw.Length); req = default; }
        }

        public void SelectCharacter(byte index)
        {
            if (!_active || State != GameState.CharacterSelect || index >= AuthConstants.PlayerPerAccount || AccountCharacters[index].ID == 0)
                return;

            SelectedCharacterIndex = index;
            _enterSent = false; // Reset before sending: an immediate server reply must not resend EnterGame.
            _loadingPhase = _mainReceived = false;
            long version = _sessionVersion;
            SetState(GameState.EnteringGame);
            if (!IsCurrent(version)) return;

            var req = CGPlayerSelectPacket.Create(index);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.CharacterSelect, in req);
            _network.SendRaw(raw);
        }

        public void SendMove(MoveFuncType func, byte rot, int x, int y, uint time = 0)
        {
            if (!_active || !_gameConnection || State != GameState.InGame)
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
                Disconnect();
            }
        }

        private void TryEnterLoadedWorld()
        {
            if (State != GameState.EnteringGame || !_loadingPhase || !_mainReceived || _enterSent) return;
            _enterSent = true;
            var enter = CGEnterGamePacket.Create();
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.EnterGame, in enter));
        }

        private async Task ConnectGameAsync(uint key) {
            RetireConnection(); // Keep the reusable auth transport; each game connection is fresh.
            long version = _sessionVersion;
            try {
                var game = _gameNetworkFactory();
                if (game == null || ReferenceEquals(game, _authNetwork)) throw new InvalidOperationException("Expected a fresh game transport");
                _network = game;
                _loginKey = key; _gameConnection = true; _active = true;
                BindNetwork(); SetState(GameState.Connecting);
                if (!IsCurrent(version)) return;
                if (_gameGateway != null) {
                    if (!(_network is WebSocketNetworkClient ws)) throw new InvalidOperationException("WebSocket game transport required");
                    await ws.ConnectToUriAsync(_gameGateway);
                }
                else await _network.ConnectAsync(_host, _gamePort);
            } catch {
                if (!_disposed && version == _sessionVersion) {
                    HandleDisconnected("Game connection failed"); OnLoginFailed?.Invoke("Game connection failed");
                }
            }
        }

        private void HandlePacket(ushort header, ReadOnlyMemory<byte> payload)
        {
            ReadOnlySpan<byte> span = payload.Span;
            if (!PacketFraming.TryReadHeader(span, out var wireHeader, out var wireLength) ||
                wireHeader != header || wireLength != span.Length)
            { HandleDisconnected("Invalid packet framing"); return; }

            bool world = _gameConnection && (State == GameState.EnteringGame || State == GameState.InGame);
            if (!world && header != GCHeaders.AuthSuccess && header != GCHeaders.Phase &&
                header != GCHeaders.LoginSuccess3 && header != GCHeaders.LoginSuccess4 &&
                header != GCHeaders.LoginFailure && header != GCHeaders.Ping) return;

            switch (header)
            {
                case GCHeaders.SealVault:
                    if (PacketFraming.TryDeserializeExactStruct<SealVaultResult>(span, out var seal) &&
                        seal.Sequence != 0 && seal.Status <= (byte)SealStatus.Locked)
                        OnSealVaultResult?.Invoke(seal);
                    else HandleDisconnected("Invalid seal result packet");
                    break;
                case GCHeaders.EmblemState:
                    if (PacketFraming.TryDeserializeExactStruct<GCEmblemStatePacket>(span, out var emblem) &&
                        emblem.ResourceType <= 16) {
                        EmblemState = emblem; OnEmblemState?.Invoke(emblem);
                    } else HandleDisconnected("Invalid emblem state packet");
                    break;
                case GCHeaders.DungeonFlow:
                    if(span.Length==15 && PacketFraming.TryDeserializeStruct<GCDungeonHudPacket>(span,out var hud))
                        DungeonFlow.HandleHudPacket(hud);
                    break;
                case GCHeaders.AuthSuccess:
                    if (!_gameConnection && State == GameState.LoggingIn && span.Length == 9 && span[8] == 1) {
                        uint key = System.Buffers.Binary.BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(4,4));
                        if (key == 0) { HandleDisconnected("Invalid login key"); OnLoginFailed?.Invoke("Invalid login key"); return; }
                        GameConnectionAttempt = ConnectGameAsync(key);
                    } else { HandleDisconnected("Authentication rejected"); OnLoginFailed?.Invoke("Authentication rejected"); }
                    break;
                case GCHeaders.Phase:
                    if (span.Length != 5) { HandleDisconnected("Invalid server phase"); break; }
                    if (span[4] == 4 && State == GameState.EnteringGame && !_enterSent) {
                        _loadingPhase = true; TryEnterLoadedWorld();
                    }
                    if (span[4] == 5 && State == GameState.EnteringGame && _enterSent) SetState(GameState.InGame);
                    break;
                case GCHeaders.MainCharacter:
                    if (PacketFraming.TryDeserializeExactStruct<GCMainCharacterPacket>(span, out var main) && main.VID != 0)
                    {
                        long session = _sessionVersion;
                        Entities.SetMainCharacter(main);
                        if (!IsCurrent(session)) break; // A view callback may disconnect/rebind.
                        if (!_versionSent && !string.IsNullOrEmpty(_clientVersion)) {
                            var version = CGClientVersionPacket.Create(_clientVersion); _versionSent = true;
                            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.ClientVersion, in version));
                            if (!IsCurrent(session)) break;
                        }
                        _mainReceived = true; TryEnterLoadedWorld();
                    }
                    else HandleDisconnected("Invalid main character packet");
                    break;
                case GCHeaders.Move:
                    if (PacketFraming.TryDeserializeExactStruct<GCMovePacket>(span, out var move)) { Clock.Observe(move.Time); Entities.ApplyMove(move); }
                    else HandleDisconnected("Invalid movement packet");
                    break;
                case GCHeaders.SyncPosition:
                    if (!Entities.TryApplySync(span)) HandleDisconnected("Invalid position sync packet");
                    break;
                case GCHeaders.LoginSuccess3:
                case GCHeaders.LoginSuccess4:
                    if (!_gameConnection || State != GameState.LoggingIn ||
                        span.Length != System.Runtime.InteropServices.Marshal.SizeOf<GCLoginSuccessPacket>() ||
                        !PacketFraming.TryDeserializeStruct<GCLoginSuccessPacket>(span, out var success))
                    { HandleDisconnected("Unexpected character list"); break; }
                    AccountCharacters[0] = success.Player0;
                    AccountCharacters[1] = success.Player1;
                    AccountCharacters[2] = success.Player2;
                    AccountCharacters[3] = success.Player3;
                    SetState(GameState.CharacterSelect);
                    OnCharacterListReceived?.Invoke();
                    break;

                case GCHeaders.LoginFailure:
                    if (State == GameState.LoggingIn && span.Length == System.Runtime.InteropServices.Marshal.SizeOf<GCLoginFailurePacket>() &&
                        PacketFraming.TryDeserializeStruct<GCLoginFailurePacket>(span, out var failure))
                    {
                        if (_gameConnection) HandleDisconnected("Game login rejected");
                        else SetState(GameState.Connected);
                        OnLoginFailed?.Invoke(failure.GetStatus());
                    }
                    break;

                case GCHeaders.CharacterAdd:
                case GCHeaders.CharacterAdd2:
                    if (PacketFraming.TryDeserializeExactStruct<GCCharacterAddPacket>(span, out var add))
                    {
                        Entities.AddOrUpdate(add);
                    }
                    else HandleDisconnected("Invalid character add packet");
                    break;

                case GCHeaders.CharAdditionalInfo:
                    if (PacketFraming.TryDeserializeExactStruct<GCCharacterAdditionalInfoPacket>(span, out var info))
                    {
                        Entities.UpdateInfo(info);
                    }
                    else HandleDisconnected("Invalid character info packet");
                    break;

                case GCHeaders.CharacterDel:
                    if (PacketFraming.TryDeserializeExactStruct<GCCharacterDeletePacket>(span, out var del))
                    {
                        Entities.Remove(del.VID);
                    }
                    else HandleDisconnected("Invalid character delete packet");
                    break;

                case GCHeaders.DamageInfo:
                    if (PacketFraming.TryDeserializeExactStruct<GCDamageInfoPacket>(span, out var dmg))
                    {
                        Combat.HandleDamageInfo(dmg);
                    }
                    else HandleDisconnected("Invalid damage packet");
                    break;

                case GCHeaders.Dead:
                    if (PacketFraming.TryDeserializeExactStruct<GCDeadPacket>(span, out var dead))
                    {
                        Entities.MarkDead(dead.VID);
                        Combat.HandleDead(dead);
                    }
                    else HandleDisconnected("Invalid death packet");
                    break;

                case GCHeaders.ItemGroundAdd:
                    if (PacketFraming.TryDeserializeExactStruct<GCItemGroundAddPacket>(span, out var groundAdd)) GroundLoot.HandleAdd(groundAdd);
                    else HandleDisconnected("Invalid ground item packet");
                    break;
                case GCHeaders.ItemOwnership:
                    if (PacketFraming.TryDeserializeExactStruct<GCItemOwnershipPacket>(span, out var ownership)) GroundLoot.HandleOwnership(ownership);
                    else HandleDisconnected("Invalid ground ownership packet");
                    break;
                case GCHeaders.ItemGroundDel:
                    if (PacketFraming.TryDeserializeExactStruct<GCItemGroundDelPacket>(span, out var groundDel)) GroundLoot.HandleRemove(groundDel.VID);
                    else HandleDisconnected("Invalid ground delete packet");
                    break;

                case GCHeaders.ItemSet:
                    if (PacketFraming.TryDeserializeExactStruct<GCItemSetPacket>(span, out var itemSet))
                    {
                        Inventory.HandleItemSet(itemSet);
                    }
                    else HandleDisconnected("Invalid inventory item packet");
                    break;

                case GCHeaders.ItemDel:
                    if (PacketFraming.TryDeserializeExactStruct<GCItemDelPacket>(span, out var itemDel))
                    {
                        Inventory.HandleItemDel(itemDel);
                    }
                    else HandleDisconnected("Invalid inventory delete packet");
                    break;

                case GCHeaders.Ping:
                    if (PacketFraming.TryDeserializeExactStruct<GCPingPacket>(span, out var ping)) {
                        Clock.Observe(ping.ServerTime);
                        _network.Send(CGHeaders.Pong, ReadOnlySpan<byte>.Empty);
                    } else HandleDisconnected("Invalid ping packet");
                    break;
            }
        }
    }
}
