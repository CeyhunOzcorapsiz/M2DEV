using System;
using System.Buffers.Binary;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Network;
using Rokin2.Protocol;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    internal sealed class ControlledNetwork : INetworkClient
    {
        public bool IsConnected { get; private set; }
        public bool Disposed { get; private set; }
        public bool HoldConnect;
        public TaskCompletionSource<bool> ConnectResult = new(TaskCreationOptions.RunContinuationsAsynchronously);
        public readonly List<(string Host, int Port)> Endpoints = new();
        public readonly List<byte[]> Sent = new();
        public event Action? OnConnected;
        public event Action<string>? OnDisconnected;
        public event Action<ushort, ReadOnlyMemory<byte>>? OnPacketReceived;
        public Task ConnectAsync(string host, int port, CancellationToken token = default)
        {
            ObjectDisposedException.ThrowIf(Disposed, this);
            Endpoints.Add((host, port));
            if (HoldConnect) return ConnectResult.Task;
            IsConnected = true; OnConnected?.Invoke(); return Task.CompletedTask;
        }
        public void Send(ushort header, ReadOnlySpan<byte> payload)
        {
            var bytes = new byte[4 + payload.Length];
            PacketFraming.WriteHeader(bytes, header, (ushort)bytes.Length); payload.CopyTo(bytes.AsSpan(4)); SendRaw(bytes);
        }
        public void SendRaw(ReadOnlySpan<byte> packet)
        {
            ObjectDisposedException.ThrowIf(Disposed, this);
            Assert.True(IsConnected); Sent.Add(packet.ToArray());
        }
        public void Receive(ushort header, byte[] packet) => OnPacketReceived?.Invoke(header, packet);
        public Action CaptureCallbacks() // Simulate callbacks already queued by the retired transport.
        {
            var connected = OnConnected; var disconnected = OnDisconnected; var packet = OnPacketReceived;
            return () => {
                connected?.Invoke();
                packet?.Invoke(GCHeaders.LoginSuccess4, SessionPackets.CharacterList());
                disconnected?.Invoke("Late EOF");
            };
        }
        public void Disconnect(string reason = "Client requested disconnect")
        {
            IsConnected = false; OnDisconnected?.Invoke(reason);
        }
        public void Dispose() { Disposed = true; Disconnect(); }
    }

    internal static class SessionPackets
    {
        public static byte[] Auth(uint key = 123456)
        {
            var bytes = new byte[9]; PacketFraming.WriteHeader(bytes, GCHeaders.AuthSuccess, 9);
            BinaryPrimitives.WriteUInt32LittleEndian(bytes.AsSpan(4), key); bytes[8] = 1; return bytes;
        }
        public static byte[] CharacterList()
        {
            var packet = new GCLoginSuccessPacket(); packet.Player0.ID = 501;
            return PacketFraming.SerializeStruct(GCHeaders.LoginSuccess4, in packet);
        }
        public static byte[] Phase(byte phase) => new byte[] { 8, 0, 5, 0, phase };
        public static byte[] Failure()
        {
            var bytes = new byte[Marshal.SizeOf<GCLoginFailurePacket>()];
            PacketFraming.WriteHeader(bytes, GCHeaders.LoginFailure, (ushort)bytes.Length);
            System.Text.Encoding.ASCII.GetBytes("WRONGPWD").CopyTo(bytes, 4); return bytes;
        }
    }

    public class SessionLifecycleTests
    {
        [Fact]
        public async Task Relog_ReusesAuthEndpoint_WithFreshGameSocketAndKey_AndNoMutationReplay()
        {
            var auth = new ControlledNetwork(); var first = new ControlledNetwork(); var second = new ControlledNetwork();
            var games = new Queue<INetworkClient>(new[] { first, second });
            using var engine = new GameEngine(auth, () => games.Dequeue());
            await engine.ConnectAsync("auth.test", 11000); engine.SetGamePort(11011);
            engine.Login("first", "auth-only");
            var lateAuth = auth.CaptureCallbacks();
            auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth(100));
            first.Receive(GCHeaders.LoginSuccess4, SessionPackets.CharacterList());
            // Empty slots cannot enter loading. Duplicate loading phases send one EnterGame.
            engine.SelectCharacter(3); Assert.Equal(GameState.CharacterSelect, engine.State);
            engine.SelectCharacter(0);
            first.Receive(GCHeaders.Phase, SessionPackets.Phase(5)); Assert.Equal(GameState.EnteringGame, engine.State);
            first.Receive(GCHeaders.MainCharacter, WorldPacketFixture.Read(0));
            first.Receive(GCHeaders.Phase, SessionPackets.Phase(4));
            first.Receive(GCHeaders.Phase, SessionPackets.Phase(4));
            first.Receive(GCHeaders.Phase, SessionPackets.Phase(5));
            Assert.Equal(GameState.InGame, engine.State);
            Assert.Single(first.Sent.FindAll(p => BinaryPrimitives.ReadUInt16LittleEndian(p) == CGHeaders.EnterGame));
            engine.Inventory.HandleItemSet(new GCItemSetPacket { Pos = ItemPos.Create(WindowType.Inventory, 0), Vnum = 123, Count = 1 });
            engine.Entities.AddOrUpdate(new GCCharacterAddPacket { VID = 55 }); engine.Entities.SetLocalPlayer(55);
            engine.Combat.HandleDamageInfo(new GCDamageInfoPacket { Damage = 123 });
            engine.DungeonFlow.HandleHudPacket(new GCDungeonHudPacket { Header = GCHeaders.DungeonFlow, Length = 15, Kind = 1, Target = 1 });
            engine.Combat.Attack(55); engine.Inventory.UseItem(0);
            var lateGame = first.CaptureCallbacks();
            engine.Relog();
            Assert.True(first.Disposed); Assert.False(auth.Disposed);
            Assert.Equal(GameState.Disconnected, engine.State);
            Assert.Null(engine.Entities.LocalPlayer); Assert.Null(engine.Inventory.GetItem(WindowType.Inventory, 0));
            Assert.Equal(0L, engine.Combat.TotalDamage); Assert.Null(engine.DungeonFlow.ActiveStage);
            Assert.All(engine.AccountCharacters, p => Assert.Equal(0u, p.ID));
            await engine.ConnectAsync("auth.test", 11000);
            lateAuth(); lateGame(); Assert.Equal(GameState.Connected, engine.State);
            engine.Login("second", "new-auth-only"); auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth(200));
            Assert.Equal(2, auth.Endpoints.Count); Assert.All(auth.Endpoints, e => Assert.Equal(11000, e.Port));
            Assert.Single(second.Endpoints); Assert.Equal(11011, second.Endpoints[0].Port);
            Assert.Single(second.Sent);
            var login = PacketFraming.DeserializeStruct<CGLogin2Packet>(second.Sent[0]);
            Assert.Equal(200u, login.LoginKey);
            Assert.Equal(GameState.LoggingIn, engine.State);
        }

        [Fact]
        public async Task MutationsAreBlockedUntilGamePhase_AndAfterDisconnect()
        {
            var auth = new ControlledNetwork(); var game = new ControlledNetwork();
            using var engine = new GameEngine(auth, () => game);
            void Mutate() {
                engine.Combat.Attack(1); engine.Inventory.UseItem(0); engine.Inventory.MoveItem(0, 1);
                engine.Inventory.EquipSeal(1, 0, 0); engine.Inventory.UnequipSeal(1, 0);
                engine.SendMove(MoveFuncType.Move, 0, 1, 1);
            }
            Mutate(); Assert.Empty(auth.Sent);
            await engine.ConnectAsync("auth.test"); Mutate(); Assert.Empty(auth.Sent);
            engine.Login("tester", "test"); auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth());
            Mutate(); Assert.Single(game.Sent);
            game.Receive(GCHeaders.LoginSuccess4, SessionPackets.CharacterList());
            Mutate(); Assert.Single(game.Sent);
            engine.SelectCharacter(0); Mutate(); Assert.Equal(2, game.Sent.Count);
            game.Receive(GCHeaders.MainCharacter, WorldPacketFixture.Read(0));
            game.Receive(GCHeaders.Phase, SessionPackets.Phase(4)); game.Receive(GCHeaders.Phase, SessionPackets.Phase(5));
            int before = game.Sent.Count; Mutate(); Assert.Equal(before + 7, game.Sent.Count);
            engine.Disconnect(); before = game.Sent.Count; Mutate(); Assert.Equal(before, game.Sent.Count);
        }

        [Fact]
        public async Task FailedGameLoginRequiresFreshAuth_NeverSendsPasswordToGame()
        {
            var auth = new ControlledNetwork(); var game = new ControlledNetwork();
            using var engine = new GameEngine(auth, () => game);
            await engine.ConnectAsync("auth.test"); engine.Login("tester", "auth-only");
            auth.Receive(GCHeaders.LoginFailure, SessionPackets.Failure()); Assert.Equal(GameState.Connected, engine.State);
            engine.Login("tester", "retry-auth"); auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth());
            string? failure = null; engine.OnLoginFailed += status => failure = status;
            game.Receive(GCHeaders.LoginFailure, SessionPackets.Failure());
            Assert.Equal("WRONGPWD", failure); Assert.Equal(GameState.Disconnected, engine.State);
            engine.Login("tester", "must-not-send"); Assert.Single(game.Sent);
            Assert.Equal(CGHeaders.Login2, BinaryPrimitives.ReadUInt16LittleEndian(game.Sent[0]));
            await engine.ConnectAsync("auth.test"); Assert.Equal(GameState.Connected, engine.State);
        }

        [Fact]
        public async Task LateGameConnectFailureCannotDisconnectNewAuthSession()
        {
            var auth = new ControlledNetwork(); var game = new ControlledNetwork { HoldConnect = true };
            using var engine = new GameEngine(auth, () => game);
            int failures = 0; engine.OnLoginFailed += _ => failures++;
            await engine.ConnectAsync("auth.test"); engine.Login("tester", "test");
            auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth()); Assert.Equal(GameState.Connecting, engine.State);
            var pending = engine.GameConnectionAttempt!;
            await engine.ConnectAsync("auth.test");
            game.ConnectResult.SetException(new IOException("Late failure"));
            await pending;
            Assert.Equal(GameState.Connected, engine.State); Assert.Equal(0, failures);
        }

        [Fact]
        public async Task LateAuthConnectFailureCannotDisconnectNewSession()
        {
            var auth = new ControlledNetwork { HoldConnect = true };
            using var engine = new GameEngine(auth);
            var pending = engine.ConnectAsync("old.test"); var late = auth.CaptureCallbacks();
            auth.HoldConnect = false; await engine.ConnectAsync("new.test");
            auth.ConnectResult.SetException(new IOException("Late failure"));
            await Assert.ThrowsAsync<IOException>(() => pending); late();
            Assert.Equal(GameState.Connected, engine.State);
        }

        [Fact]
        public async Task CurrentGameConnectFailureClosesSocketAndAllowsFreshAuth()
        {
            var auth = new ControlledNetwork(); var game = new ControlledNetwork { HoldConnect = true };
            using var engine = new GameEngine(auth, () => game);
            int failures = 0; engine.OnLoginFailed += _ => failures++;
            await engine.ConnectAsync("auth.test"); engine.Login("tester", "test");
            auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth());
            var pending = engine.GameConnectionAttempt!;
            game.ConnectResult.SetException(new IOException("Connect failed")); await pending;
            Assert.Equal(GameState.Disconnected, engine.State); Assert.Equal(1, failures);
            Assert.True(game.Disposed); Assert.False(auth.Disposed);
            await engine.ConnectAsync("auth.test"); Assert.Equal(GameState.Connected, engine.State);
        }

        [Fact]
        public async Task CancellingFromStateNotificationDoesNotOpenSocketOrSendCredentials()
        {
            var auth = new ControlledNetwork(); using var engine = new GameEngine(auth);
            Action<GameState> cancelConnect = state => { if (state == GameState.Connecting) engine.Disconnect(); };
            engine.OnStateChanged += cancelConnect;
            await engine.ConnectAsync("auth.test");
            Assert.Empty(auth.Endpoints); Assert.Equal(GameState.Disconnected, engine.State);
            engine.OnStateChanged -= cancelConnect;
            await engine.ConnectAsync("auth.test");
            engine.OnStateChanged += state => { if (state == GameState.LoggingIn) engine.Disconnect(); };
            engine.Login("tester", "must-not-send");
            Assert.Empty(auth.Sent); Assert.Equal(GameState.Disconnected, engine.State);
        }

        [Theory]
        [InlineData(false)] [InlineData(true)]
        public async Task CharacterListIsRejectedOnAuthOrWithWrongSize(bool oversized)
        {
            var auth = new ControlledNetwork(); var game = new ControlledNetwork();
            using var engine = new GameEngine(auth, () => game);
            await engine.ConnectAsync("auth.test"); engine.Login("tester", "test");
            var packet = SessionPackets.CharacterList();
            if (oversized) {
                auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth());
                Array.Resize(ref packet, packet.Length + 1);
                PacketFraming.WriteHeader(packet, GCHeaders.LoginSuccess4, (ushort)packet.Length);
                game.Receive(GCHeaders.LoginSuccess4, packet);
            } else auth.Receive(GCHeaders.LoginSuccess4, packet);
            Assert.Equal(GameState.Disconnected, engine.State);
            Assert.All(engine.AccountCharacters, p => Assert.Equal(0u, p.ID));
        }

        [Fact]
        public async Task DisposeClosesAuthAndGame_AndRejectsReconnect()
        {
            var auth = new ControlledNetwork(); var game = new ControlledNetwork();
            var engine = new GameEngine(auth, () => game);
            await engine.ConnectAsync("auth.test"); engine.Login("tester", "test");
            auth.Receive(GCHeaders.AuthSuccess, SessionPackets.Auth()); var late = game.CaptureCallbacks();
            engine.Dispose(); engine.Dispose(); late();
            Assert.True(auth.Disposed); Assert.True(game.Disposed);
            Assert.Equal(GameState.Disconnected, engine.State);
            await Assert.ThrowsAsync<ObjectDisposedException>(() => engine.ConnectAsync("auth.test"));
        }
    }
}
