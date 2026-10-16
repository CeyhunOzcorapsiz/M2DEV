using System;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Protocol;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class SealLiveStateTests
    {
        [Fact]
        public void VaultAndEquipmentCellsDoNotAliasAt256()
        {
            var inventory = new InventoryController(new MockNetworkClient());
            foreach (var window in new[] { WindowType.DragonSoul, WindowType.Equipment }) {
                inventory.HandleItemSet(new GCItemSetPacket { Pos = ItemPos.Create(window, 0), Vnum = 205000, Count = 1 });
                inventory.HandleItemSet(new GCItemSetPacket { Pos = ItemPos.Create(window, 256), Vnum = 205010, Count = 1 });
                Assert.Equal(205000u, inventory.GetItem(window, 0)!.Vnum);
                Assert.Equal(205010u, inventory.GetItem(window, 256)!.Vnum);
                inventory.HandleItemDel(new GCItemDelPacket { Pos = ItemPos.Create(window, 256) });
                Assert.Null(inventory.GetItem(window, 256));
                Assert.Equal(205000u, inventory.GetItem(window, 0)!.Vnum);
            }
        }
        [Fact]
        public async Task SealResultIsDeliveredWithoutOptimisticInventoryMutation()
        {
            using var s = await WorldHarness.CreateAsync();
            s.Engine.Inventory.HandleItemSet(new GCItemSetPacket { Pos = ItemPos.Create(WindowType.DragonSoul, 256), Vnum = 205000, Count = 1 });
            SealVaultResult? result = null;
            s.Engine.OnSealVaultResult += value => result = value;
            s.Engine.Inventory.EquipSeal(3, 256, 0);
            Assert.NotNull(s.Engine.Inventory.GetItem(WindowType.DragonSoul, 256));
            var packet = new SealVaultResult { Sequence=3, Action=1, Slot=0, Status=(byte)SealStatus.Busy };
            s.Feed(PacketFraming.SerializeStruct(GCHeaders.SealVault, in packet));
            Assert.Equal(SealStatus.Busy, (SealStatus)result!.Value.Status);
            Assert.NotNull(s.Engine.Inventory.GetItem(WindowType.DragonSoul, 256));
        }
        [Fact]
        public async Task ProductionEmblemStateIsDecoded_AndClearedOnDisconnect()
        {
            using var s = await WorldHarness.CreateAsync();
            s.Feed(14);
            var state = s.Engine.EmblemState!.Value;
            Assert.Equal(1, state.ResourceType); Assert.Equal(2, state.Stacks);
            Assert.Equal(800u, state.RemainingMs); Assert.Equal(1250u, state.TotalMs);
            s.Engine.Disconnect(); Assert.Null(s.Engine.EmblemState);
        }
        [Fact]
        public async Task MalformedEmblemStateFailsClosed_AndAuthIgnoresWorldState()
        {
            using var s = await WorldHarness.CreateAsync();
            var packet = WorldPacketFixture.Read(14); Array.Resize(ref packet, packet.Length+1);
            PacketFraming.WriteHeader(packet, GCHeaders.EmblemState, (ushort)packet.Length);
            s.Feed(packet); Assert.Equal(GameState.Disconnected, s.Engine.State);
            await s.Engine.ConnectAsync("127.0.0.1");
            s.Auth.SimulateReceiveRaw(GCHeaders.EmblemState, WorldPacketFixture.Read(14));
            Assert.Null(s.Engine.EmblemState); Assert.Equal(GameState.Connected, s.Engine.State);
        }
        [Fact]
        public async Task SkillAndTempoUseTypedPackets_AndCannotSendAfterDisconnect()
        {
            using var s = await WorldHarness.CreateAsync();
            s.Engine.Combat.UseSkill(1, 99);
            Assert.Equal(CGHeaders.Target, s.Game.SentPackets[0].Header);
            var skill = PacketFraming.DeserializeStruct<CGUseSkillPacket>(s.Game.SentPackets[1].Packet);
            Assert.Equal(12, skill.Length); Assert.Equal(1u, skill.Skill); Assert.Equal(99u, skill.TargetVID);
            s.Engine.Combat.PressTempo(5);
            var input = PacketFraming.DeserializeStruct<CGEmblemInputPacket>(s.Game.SentPackets[2].Packet);
            Assert.Equal(9, input.Length); Assert.Equal(5u, input.Sequence); Assert.Equal(1, input.Action);
            s.Engine.Combat.PressTempo(0); Assert.Equal(3, s.Game.SentPackets.Count);
            s.Engine.Disconnect(); s.Game.SentPackets.Clear();
            s.Engine.Combat.UseSkill(1, 99); s.Engine.Combat.PressTempo(6);
            Assert.Empty(s.Game.SentPackets);
        }
    }
}
