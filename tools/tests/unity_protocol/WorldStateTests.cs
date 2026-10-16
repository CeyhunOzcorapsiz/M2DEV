using System;
using System.Buffers.Binary;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Protocol;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    internal static class WorldPacketFixture
    {
        [DllImport("rokin2_crypto", CallingConvention = CallingConvention.Cdecl)]
        private static extern int rokin_test_world_packet(int kind, byte[] output, int capacity);
        public static byte[] Read(int kind)
        {
            var bytes = new byte[4096]; int count = rokin_test_world_packet(kind, bytes, bytes.Length);
            Assert.InRange(count, 4, bytes.Length); Array.Resize(ref bytes, count); return bytes;
        }
    }

    internal sealed class WorldHarness : IDisposable
    {
        public readonly MockNetworkClient Auth = new();
        public readonly MockNetworkClient Game = new();
        public GameEngine Engine { get; }
        private WorldHarness() { Engine = new GameEngine(Auth, () => Game); }
        public static async Task<WorldHarness> CreateAsync(bool inGame = true)
        {
            var result = new WorldHarness(); await result.Engine.ConnectAsync("127.0.0.1");
            result.Engine.Login("Tester", "fixture-only"); result.Auth.SimulateReceiveRaw(GCHeaders.AuthSuccess, SessionPackets.Auth());
            result.Game.SimulateReceiveRaw(GCHeaders.LoginSuccess4, SessionPackets.CharacterList()); result.Engine.SelectCharacter(0);
            result.Game.SimulateReceiveRaw(GCHeaders.Phase, SessionPackets.Phase(4));
            if (inGame) {
                result.Game.SimulateReceiveRaw(GCHeaders.MainCharacter, WorldPacketFixture.Read(0));
                result.Game.SimulateReceiveRaw(GCHeaders.Phase, SessionPackets.Phase(5));
            }
            result.Game.SentPackets.Clear(); return result;
        }
        public void Feed(int kind) => Feed(WorldPacketFixture.Read(kind));
        public void Feed(byte[] bytes) => Game.SimulateReceiveRaw(BinaryPrimitives.ReadUInt16LittleEndian(bytes), bytes);
        public void Dispose() => Engine.Dispose();
    }

    public class WorldStateTests
    {
        [Fact]
        public async Task ProductionMainCharacterAndTypes_CreateLocalPlayerWithoutManualSetLocalPlayer()
        {
            using var s = await WorldHarness.CreateAsync(inGame: false);
            int spawned = 0, updated = 0;
            s.Engine.Entities.OnEntitySpawned += _ => spawned++; s.Engine.Entities.OnEntityUpdated += _ => updated++;
            s.Feed(0);
            var local = Assert.IsType<Entity>(s.Engine.Entities.LocalPlayer);
            Assert.Equal(10001u, local.VID); Assert.Equal("Tester", local.Name);
            Assert.Equal(CharacterType.Player, local.Type); Assert.Equal(6, (byte)local.Type);
            Assert.Equal(150000, local.X); Assert.Equal(250000, local.Y); Assert.Equal(30, local.Z);
            Assert.Equal(4, local.RaceNum); Assert.Equal(2, local.Empire); Assert.Equal(1, local.SkillGroup);
            Assert.Equal(GameState.EnteringGame, s.Engine.State);
            s.Feed(3); s.Feed(12);
            Assert.Same(local, s.Engine.Entities.LocalPlayer); Assert.Equal(75u, local.Level);
            Assert.Equal(1, spawned); Assert.Equal(2, updated);
            s.Feed(1); s.Feed(2);
            Assert.Equal(CharacterType.Monster, s.Engine.Entities.GetEntity(20002)!.Type);
            var stone = s.Engine.Entities.GetEntity(20003)!;
            Assert.Equal(CharacterType.Stone, stone.Type); Assert.True(stone.IsDead);
            Assert.Equal(0x12345678u, stone.AffectFlag0); Assert.Equal(0x87654321u, stone.AffectFlag1);
        }

        [Fact]
        public async Task ProductionMovement_SamplesWrappedClock_ThenSyncCorrectsAndCancelsMotion()
        {
            using var s = await WorldHarness.CreateAsync();
            s.Engine.Entities.Clear();
            s.Feed(4); Assert.Empty(s.Engine.Entities.AllEntities); // Unknown move cannot invent a spawn.
            s.Feed(0); s.Feed(1); s.Feed(4);
            var mob = s.Engine.Entities.GetEntity(20002)!;
            Assert.Equal(150800, mob.X); Assert.Equal(250900, mob.Y); Assert.Equal(90f, mob.Angle);
            var motion = Assert.IsType<EntityMovement>(mob.Movement);
            Assert.Equal((byte)MoveFuncType.Move, motion.Function); Assert.Equal(2, motion.Argument);
            Assert.Equal(150500d, mob.SamplePosition(0xffffffef).X);
            Assert.Equal(150650d, mob.SamplePosition(134).X); Assert.Equal(250700d, mob.SamplePosition(134).Y);
            Assert.Equal(150800d, mob.SamplePosition(284).X);
            s.Feed(5);
            Assert.Null(mob.Movement); Assert.Equal(-12345, mob.X); Assert.Equal(6789, mob.Y);
            Assert.Equal(150600, s.Engine.Entities.LocalPlayer!.X); Assert.Equal(250700, s.Engine.Entities.LocalPlayer.Y);
            Assert.Equal(30, mob.Z);
        }

        [Fact]
        public async Task SupersedingMoveStartsAtPresentationPosition_WithoutChangingServerClock()
        {
            using var s = await WorldHarness.CreateAsync(); s.Feed(1); s.Feed(4);
            var mob = s.Engine.Entities.GetEntity(20002)!;
            var move = PacketFraming.DeserializeStruct<GCMovePacket>(WorldPacketFixture.Read(4));
            move.Time = 134; move.X = 151100; move.Y = 251000;
            s.Feed(PacketFraming.SerializeStruct(GCHeaders.Move, in move));
            Assert.Equal(150650d, mob.SamplePosition(134).X);
            Assert.Equal(151100d, mob.SamplePosition(434).X);
            move.Func = (byte)MoveFuncType.Wait; move.X = 151000;
            s.Feed(PacketFraming.SerializeStruct(GCHeaders.Move, in move));
            Assert.Null(mob.Movement); Assert.Equal(151000, mob.X);
        }

        [Fact]
        public void MovementMathWidensBeforeSubtractingInt32Coordinates()
        {
            var movement = new EntityMovement(new WorldPosition(int.MinValue, int.MaxValue, 0),
                new WorldPosition(int.MaxValue, int.MinValue, 0), new GCMovePacket { Time = 100, Duration = 100 });
            Assert.Equal(-0.5, movement.Sample(150).X); Assert.Equal(-0.5, movement.Sample(150).Y);
        }

        [Fact]
        public async Task ProductionDeathRespawnAndRemoval_UpdateWorldAndNotifyViewsOnce()
        {
            using var s = await WorldHarness.CreateAsync();
            int spawned = 0, removed = 0; uint dead = 0;
            s.Engine.Entities.OnEntitySpawned += _ => spawned++; s.Engine.Entities.OnEntityDespawned += _ => removed++;
            s.Engine.Combat.OnTargetDied += vid => dead = vid;
            s.Feed(1); s.Feed(4); s.Feed(6);
            var mob = s.Engine.Entities.GetEntity(20002)!;
            Assert.True(mob.IsDead); Assert.Equal((byte)CharacterState.Dead, mob.StateFlag);
            Assert.Null(mob.Movement); Assert.Equal(20002u, dead);
            s.Feed(4); Assert.Null(mob.Movement); // Dead entities do not resume walking.
            s.Feed(11); Assert.False(mob.IsDead); Assert.Equal(1, spawned);
            s.Feed(10); s.Feed(10); Assert.Null(s.Engine.Entities.GetEntity(20002)); Assert.Equal(1, removed);
            s.Feed(4); Assert.Null(s.Engine.Entities.GetEntity(20002));
            s.Feed(11); Assert.Equal(2, spawned);
        }

        [Fact]
        public async Task CombinedDamageFlagsRemainDistinctFromNormalDamage()
        {
            using var s = await WorldHarness.CreateAsync();
            DamageFlag received = DamageFlag.None; s.Engine.Combat.OnDamageReceived += (_, _, flags) => received = flags;
            var packet = new GCDamageInfoPacket { TargetVID = 20002, Damage = 120, Flag = 1 | 16 | 32 };
            s.Feed(PacketFraming.SerializeStruct(GCHeaders.DamageInfo, in packet));
            Assert.Equal(DamageFlag.Normal | DamageFlag.Penetrate | DamageFlag.Critical, received);
            Assert.False(received.HasFlag(DamageFlag.Poison)); Assert.False(received.HasFlag(DamageFlag.Miss));
        }

        [Fact]
        public async Task ProductionLoot_RequestsPickupWithoutGrantOrRemoval_UntilServerPacketsArrive()
        {
            using var s = await WorldHarness.CreateAsync(inGame: false);
            s.Feed(8); Assert.Empty(s.Engine.GroundLoot.Items); // Ownership cannot invent loot.
            s.Feed(7); s.Feed(8);
            var item = Assert.IsType<GroundItem>(s.Engine.GroundLoot.GetItem(30003));
            Assert.Equal(60064u, item.Vnum); Assert.Equal(150700, item.X); Assert.Equal(250600, item.Y); Assert.Equal(20, item.Z);
            Assert.Equal("Tester", item.OwnerName);
            Assert.False(s.Engine.GroundLoot.TryPickup(30003)); Assert.Empty(s.Game.SentPackets);
            s.Feed(0);
            s.Game.SimulateReceiveRaw(GCHeaders.Phase, SessionPackets.Phase(5));
            s.Game.SentPackets.Clear();
            Assert.False(s.Engine.GroundLoot.TryPickup(99999)); Assert.Empty(s.Game.SentPackets);
            Assert.True(s.Engine.GroundLoot.TryPickup(30003));
            var sent = Assert.Single(s.Game.SentPackets);
            Assert.Equal(CGHeaders.ItemPickup, sent.Header); Assert.Equal(8, sent.Packet.Length);
            Assert.Equal(30003u, PacketFraming.DeserializeStruct<CGItemPickupPacket>(sent.Packet).VID);
            Assert.Same(item, s.Engine.GroundLoot.GetItem(30003)); Assert.Null(s.Engine.Inventory.GetItem(WindowType.Inventory, 3));
            // Server inventory and ground-removal messages are independent acknowledgements.
            s.Feed(13); Assert.Same(item, s.Engine.GroundLoot.GetItem(30003));
            Assert.Equal(60064u, s.Engine.Inventory.GetItem(WindowType.Inventory, 3)!.Vnum);
            s.Feed(9); Assert.Null(s.Engine.GroundLoot.GetItem(30003));
            Assert.Equal(60064u, s.Engine.Inventory.GetItem(WindowType.Inventory, 3)!.Vnum);
        }

        [Fact]
        public async Task DisconnectClearsWorldAndLoot_NotifiesViews_AndFencesOldPackets()
        {
            using var s = await WorldHarness.CreateAsync(); s.Feed(0); s.Feed(1); s.Feed(7);
            var removed = new List<uint>(); var lootRemoved = new List<uint>();
            s.Engine.Entities.OnEntityDespawned += removed.Add; s.Engine.GroundLoot.OnLootRemoved += lootRemoved.Add;
            s.Engine.Relog();
            Assert.Null(s.Engine.Entities.LocalPlayer); Assert.Empty(s.Engine.Entities.AllEntities); Assert.Empty(s.Engine.GroundLoot.Items);
            Assert.Equal(2, removed.Count); Assert.Equal(30003u, Assert.Single(lootRemoved));
            Assert.False(s.Engine.GroundLoot.TryPickup(30003));
            s.Feed(0); s.Feed(7); Assert.Empty(s.Engine.Entities.AllEntities); Assert.Empty(s.Engine.GroundLoot.Items);
        }

        [Fact]
        public async Task PartialSyncIsRejectedBeforeAnyRowChanges_UnknownRowsDontCreateEntities()
        {
            using var s = await WorldHarness.CreateAsync(); s.Feed(0); s.Feed(1);
            var bytes = WorldPacketFixture.Read(5); Array.Resize(ref bytes, bytes.Length - 1);
            PacketFraming.WriteHeader(bytes, GCHeaders.SyncPosition, (ushort)bytes.Length);
            Assert.False(s.Engine.Entities.TryApplySync(bytes));
            Assert.Equal(150500, s.Engine.Entities.GetEntity(20002)!.X); Assert.Equal(150000, s.Engine.Entities.LocalPlayer!.X);
            s.Engine.Entities.Clear(); Assert.True(s.Engine.Entities.TryApplySync(WorldPacketFixture.Read(5)));
            Assert.Empty(s.Engine.Entities.AllEntities);
            s.Feed(bytes); Assert.Equal(GameState.Disconnected, s.Engine.State);
        }

        public static IEnumerable<object[]> InvalidFixedPackets()
        {
            foreach (int kind in new[] { 0, 1, 4, 6, 7, 8, 9, 10, 12, 13 })
                foreach (int delta in new[] { -1, 1 }) yield return new object[] { kind, delta };
        }
        [Theory, MemberData(nameof(InvalidFixedPackets))]
        public async Task FixedWorldPacketsRequireExactProductionSize(int kind, int delta)
        {
            using var s = await WorldHarness.CreateAsync();
            var bytes = WorldPacketFixture.Read(kind); Array.Resize(ref bytes, bytes.Length + delta);
            PacketFraming.WriteHeader(bytes, BinaryPrimitives.ReadUInt16LittleEndian(bytes), (ushort)bytes.Length);
            s.Feed(bytes); Assert.Equal(GameState.Disconnected, s.Engine.State);
            Assert.Empty(s.Engine.Entities.AllEntities); Assert.Empty(s.Engine.GroundLoot.Items);
            Assert.Null(s.Engine.Inventory.GetItem(WindowType.Inventory, 3));
        }

        [Fact]
        public async Task WorldPacketsFromAuthCannotSpawnEntitiesOrLoot()
        {
            var auth = new MockNetworkClient(); using var engine = new GameEngine(auth);
            await engine.ConnectAsync("127.0.0.1");
            foreach (int kind in new[] { 0, 1, 4, 7, 8, 13 }) {
                var bytes = WorldPacketFixture.Read(kind); auth.SimulateReceiveRaw(BinaryPrimitives.ReadUInt16LittleEndian(bytes), bytes);
            }
            Assert.Equal(GameState.Connected, engine.State); Assert.Empty(engine.Entities.AllEntities); Assert.Empty(engine.GroundLoot.Items);
            Assert.Null(engine.Inventory.GetItem(WindowType.Inventory, 3));
        }
    }
}
