using System;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Protocol;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class PcSceneCoreTests
    {
        [Fact]
        public async Task AttackSelectsServerTargetFirst_AndSessionGatesBothPackets()
        {
            using var s = await WorldHarness.CreateAsync(inGame: false);
            s.Engine.Combat.Attack(20002); Assert.Empty(s.Game.SentPackets);
            s.Feed(0); s.Feed(SessionPackets.Phase(5)); s.Game.SentPackets.Clear();
            s.Engine.Combat.Attack(20002);
            Assert.Equal(2, s.Game.SentPackets.Count);
            var selected = s.Game.SentPackets[0]; Assert.Equal(CGHeaders.Target, selected.Header);
            Assert.Equal(8, selected.Packet.Length);
            Assert.Equal(20002u, PacketFraming.DeserializeStruct<CGTargetPacket>(selected.Packet).TargetVID);
            Assert.Equal(CGHeaders.Attack, s.Game.SentPackets[1].Header);
            s.Engine.Disconnect(); s.Game.SentPackets.Clear();
            s.Engine.Combat.Attack(20002); Assert.Empty(s.Game.SentPackets);
        }

        [Fact]
        public void ServerClockUsesMonotonicReceiptTimeAndWrapsWithoutUnityTimeScale()
        {
            uint local = 0xfffffff0; var clock = new ServerClock(() => local);
            Assert.False(clock.IsSynchronized); Assert.Equal(0u, clock.Now);
            clock.Observe(0xfffffff8); local = 16;
            Assert.True(clock.IsSynchronized); Assert.Equal(24u, clock.Now);
            clock.Reset(); Assert.False(clock.IsSynchronized); Assert.Equal(0u, clock.Now);
        }
        [Fact]
        public void CoordinateProjectionSubtractsOriginBeforeFloatConversion()
        {
            var coordinates = new SceneCoordinates(int.MaxValue, int.MinValue, 500);
            var point = coordinates.Project(new WorldPosition((double)int.MaxValue - 100, (double)int.MinValue + 200, 600));
            Assert.Equal(-1, point.X); Assert.Equal(1, point.Y); Assert.Equal(-2, point.Z);
        }
        [Theory]
        [InlineData("")] [InlineData("-1")] [InlineData("2147483648")] [InlineData("2026-10-16")]
        public void InvalidServerVersionCannotBeSent(string version) => Assert.Throws<ArgumentException>(() => CGClientVersionPacket.Create(version));

        [Fact]
        public async Task LoadingWaitsForMainCharacter_AndVersionPrecedesEnterGameOnce()
        {
            using var s = await WorldHarness.CreateAsync(inGame: false);
            s.Engine.SetClientVersion("20261016");
            Assert.Empty(s.Game.SentPackets); // LOADING alone does not mean scene data exists.
            s.Game.SimulateReceiveRaw(GCHeaders.Phase, SessionPackets.Phase(5));
            Assert.Equal(GameState.EnteringGame, s.Engine.State);
            s.Feed(0);
            Assert.Equal(2, s.Game.SentPackets.Count);
            Assert.Equal(CGHeaders.ClientVersion, s.Game.SentPackets[0].Header);
            Assert.Equal(CGHeaders.EnterGame, s.Game.SentPackets[1].Header);
            Assert.Equal(70, s.Game.SentPackets[0].Packet.Length);
            Assert.Equal(70, Marshal.SizeOf<CGClientVersionPacket>());
            s.Feed(0); Assert.Equal(2, s.Game.SentPackets.Count);
            s.Game.SimulateReceiveRaw(GCHeaders.Phase, SessionPackets.Phase(5)); Assert.Equal(GameState.InGame, s.Engine.State);
        }
        [Fact]
        public async Task MainCharacterViewDisconnectCannotSendVersionOnRetiredSession()
        {
            using var s = await WorldHarness.CreateAsync(inGame: false);
            s.Engine.SetClientVersion("20261016");
            s.Auth.SentPackets.Clear();
            s.Engine.Entities.OnEntitySpawned += _ => s.Engine.Disconnect();
            s.Feed(0);
            Assert.Equal(GameState.Disconnected, s.Engine.State);
            Assert.Empty(s.Game.SentPackets);
            Assert.Empty(s.Auth.SentPackets);
        }
        [Fact]
        public async Task PingAnchorsClockAndRepliesWithHeaderOnlyPong_ThenDisconnectResetsClock()
        {
            using var s = await WorldHarness.CreateAsync();
            var ping = new GCPingPacket { ServerTime = 123456 }; Assert.Equal(8, Marshal.SizeOf<GCPingPacket>());
            s.Feed(PacketFraming.SerializeStruct(GCHeaders.Ping, in ping));
            Assert.True(s.Engine.Clock.IsSynchronized);
            var pong = Assert.Single(s.Game.SentPackets); Assert.Equal(CGHeaders.Pong, pong.Header); Assert.Equal(4, pong.Packet.Length);
            s.Engine.Disconnect(); Assert.False(s.Engine.Clock.IsSynchronized);
        }
        [Fact]
        public async Task TruncatedPingFailsClosed()
        {
            using var s = await WorldHarness.CreateAsync();
            s.Feed(new byte[] { 7, 0, 4, 0 }); Assert.Equal(GameState.Disconnected, s.Engine.State);
            Assert.Equal("Invalid ping packet", s.Engine.LastDisconnectReason);
            await s.Engine.ConnectAsync("auth.test");
            Assert.Empty(s.Engine.LastDisconnectReason);
        }
    }
}
