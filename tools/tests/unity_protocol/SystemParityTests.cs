using System;
using System.Collections.Generic;
using Rokin2.Game;
using Rokin2.Network;
using Rokin2.Protocol;
using Rokin2.UI;
using Xunit;

namespace Rokin2.Protocol.Tests
{

    public class SystemParityTests
    {
        [Fact]
        public void ExtendedInventory_PagesAndIndexing_EnforcesBounds()
        {
            var net = new MockNetworkClient();
            var storage = new StorageController(net);

            storage.SetCurrencies(150_000_000L, 5);
            Assert.Equal(150_000_000L, storage.Yang);
            Assert.Equal(5, storage.Cheque);

            // Test page switching
            storage.SetActiveInventoryPage(2);
            Assert.Equal(2, storage.ActiveInventoryPage);

            storage.SetActiveInventoryPage(99); // Invalid page
            Assert.Equal(2, storage.ActiveInventoryPage); // Should remain 2

            // Add item to page 0 slot 0 (globalCell 0)
            var sword = new ItemInstance { Vnum = 19, Count = 1 };
            storage.SetInventoryItem(0, sword);
            Assert.Equal(sword, storage.GetInventoryItem(0, 0));
            Assert.Null(storage.GetInventoryItem(1, 0)); // Page 1 slot 0 is empty

            // Add item to page 3 slot 44 (globalCell 179)
            var potion = new ItemInstance { Vnum = 27003, Count = 200 };
            storage.SetInventoryItem(179, potion);
            Assert.Equal(potion, storage.GetInventoryItem(3, 44));

            // Move item
            storage.MoveInventoryItem(0, 5);
            Assert.Single(net.SentPackets);
        }

        [Fact]
        public void MaterialStorage_FourCategories_PartitionAndDeposit()
        {
            var net = new MockNetworkClient();
            var storage = new StorageController(net);

            var stone = new ItemInstance { Vnum = 28430, Count = 1 }; // Kavrama Taşı+4
            storage.SetMaterialItem(MaterialCategory.Stone, 0, stone);

            Assert.Equal(stone, storage.GetMaterialItem(MaterialCategory.Stone, 0));
            Assert.Null(storage.GetMaterialItem(MaterialCategory.Upgrade, 0)); // Upgrade tab should be isolated

            // Deposit packet creation
            storage.DepositToMaterialStorage(0, 10, 5);
            Assert.Single(net.SentPackets);
            Assert.Equal(CGHeaders.MaterialStorage, net.SentPackets[0].Header);
        }

        [Fact]
        public void MailboxController_PaginationAndUnreadCount()
        {
            var net = new MockNetworkClient();
            var mailbox = new MailboxController(net);

            var mail1 = new MailEntry
            {
                Id = 101,
                Sender = "Sistem",
                Title = "Ödül Teslimatı",
                IsRead = false,
                IsClaimed = false,
                AttachedItem = new ItemInstance { Vnum = 71095, Count = 1 },
                AttachedAmount = 1
            };

            var mail2 = new MailEntry
            {
                Id = 102,
                Sender = "Köy Gardiyanı",
                Title = "Hoş Geldiniz",
                IsRead = true,
                IsClaimed = true
            };

            mailbox.AddMailLocally(mail1);
            mailbox.AddMailLocally(mail2);

            Assert.Equal(2, mailbox.Mails.Count);
            Assert.Equal(1, mailbox.UnreadCount);
            Assert.Equal(1, mailbox.ClaimableCount);

            // Claim attachment
            mailbox.ClaimAttachment(101);
            Assert.Single(net.SentPackets);
            Assert.Equal(CGHeaders.Mailbox, net.SentPackets[0].Header);

            // Simulate claim success
            mailbox.HandleClaimSuccess(101);
            Assert.Equal(0, mailbox.ClaimableCount);
            Assert.Null(mail1.AttachedItem);
        }

        [Fact]
        public void CraftRoute_PityProgression_GuaranteedAt100()
        {
            var net = new MockNetworkClient();
            var craft = new CraftRouteController(net);

            // Step 8 (+9 upgrade) with 15% base success
            int successPercent = 15;
            byte step = 8;

            Assert.Equal(0, craft.GetPityForStep(step));
            Assert.False(CraftRouteController.IsGuaranteed(craft.GetPityForStep(step)));

            // 1st failure: gains 15 pity -> 15
            craft.HandleCraftOutcome(step, success: false, successPercent);
            Assert.Equal(15, craft.GetPityForStep(step));

            // Simulate multiple failures until pity reaches 100
            for (int i = 0; i < 6; i++)
            {
                craft.HandleCraftOutcome(step, success: false, successPercent);
            }
            Assert.Equal(100, craft.GetPityForStep(step));
            Assert.True(CraftRouteController.IsGuaranteed(craft.GetPityForStep(step)));

            // Next attempt succeeds -> pity resets to 0
            craft.HandleCraftOutcome(step, success: true, successPercent);
            Assert.Equal(0, craft.GetPityForStep(step));

            // Verify worst case attempts formula: 100 / 15 ceil = 7 failures + 1 guaranteed = 8 attempts
            int worstCase = CraftRouteController.CalculateWorstCaseAttempts(15);
            Assert.Equal(8, worstCase);
        }

        [Fact]
        public void SealVault_14Slots_RulesAndResonance()
        {
            var net = new MockNetworkClient();
            var vault = new SealVaultSystem(net)
            {
                CharacterJob = 0 // Warrior
            };

            var warriorCore = new SealInstance
            {
                Vnum = 205000,
                Name = "Kızıl Tempo Çekirdeği",
                Category = SealCategory.School,
                TargetJob = 0,
                AttackPowerBonus = 50,
                BossDamagePercent = 10
            };

            var suraCore = new SealInstance
            {
                Vnum = 205080,
                Name = "Büyülü Keskinlik Çekirdeği",
                Category = SealCategory.School,
                TargetJob = 2 // Sura
            };

            var oathSeal = new SealInstance
            {
                Vnum = 205200,
                Name = "Demir Nöbet Yemini",
                Category = SealCategory.Oath,
                TargetJob = 0xFF,
                MaxHpBonus = 2000,
                MetinDamagePercent = 15
            };

            // Slot 0: Core slot can accept School seal
            Assert.Equal(SealStatus.Ok, vault.CanEquipSeal(0, warriorCore));
            Assert.True(vault.EquipSealLocally(0, warriorCore));

            // Cannot equip Sura core to Warrior character
            Assert.Equal(SealStatus.WrongClass, vault.CanEquipSeal(0, suraCore));

            // Slot 1: Oath slot rejects School seal
            Assert.Equal(SealStatus.WrongSlot, vault.CanEquipSeal(1, warriorCore));

            // Slot 1: Oath slot accepts Oath seal
            Assert.Equal(SealStatus.Ok, vault.CanEquipSeal(1, oathSeal));
            Assert.True(vault.EquipSealLocally(1, oathSeal));

            // Duplicate seal rejection
            Assert.Equal(SealStatus.DuplicateSeal, vault.CanEquipSeal(2, oathSeal));

            // Resonance calculation
            var resonance = vault.CalculateResonance();
            Assert.Equal(50, resonance.TotalAttackPower);
            Assert.Equal(10, resonance.TotalBossDamagePercent);
            Assert.Equal(15, resonance.TotalMetinDamagePercent);
            Assert.Equal(2000, resonance.TotalMaxHp);
        }

        [Fact]
        public void DungeonFlow_HUDPacketParsing_ProgressAndClearing()
        {
            var net = new MockNetworkClient();
            var flow = new DungeonFlowController(net);

            DungeonStageInfo? received = null;
            flow.OnDungeonHudUpdated += stage => received = stage;

            var packet = new GCDungeonHudPacket
            {
                Header = DungeonFlowConstants.GCHeader,
                Length = 15,
                Stage = 3,
                Kind = (byte)DungeonGoalKind.Monsters,
                Progress = 45,
                Target = 50,
                ElapsedSec = 120,
                LimitSec = 600,
                Cleared = 0
            };

            flow.HandleHudPacket(packet);

            Assert.NotNull(received);
            Assert.Equal(3, received!.Stage);
            Assert.Equal(DungeonGoalKind.Monsters, received.GoalKind);
            Assert.Equal(90f, received.ProgressPercent);
            Assert.Equal(480, received.RemainingSec);
            Assert.Equal("Canavarları Yok Et: 45/50", received.GoalDescription);
            Assert.False(received.IsCleared);
        }

        [Fact]
        public void ItemTooltip_FormattingAndComparison()
        {
            var sword = new ItemInstance
            {
                Vnum = 19,
                Count = 1
            };
            sword.Attributes[0] = new PlayerItemAttribute { Type = 1, Value = 1000 }; // 1000 Max HP
            sword.Attributes[1] = new PlayerItemAttribute { Type = 5, Value = 10 };   // 10% Kritik
            sword.Sockets[0] = 28430; // Kavrama Taşı+4

            var equippedSword = new ItemInstance { Vnum = 10 };

            var tooltip = ItemTooltipFormatter.FormatItem("Kılıç", 9, sword, equippedSword);

            Assert.Equal("Kılıç +9", tooltip.Title);
            Assert.Equal(ItemRarity.Rare, tooltip.Rarity);
            Assert.Equal(2, tooltip.Attributes.Count);
            Assert.Single(tooltip.ComparisonDiffs);
            Assert.Contains("+2 Fazla Efsun", tooltip.ComparisonDiffs[0]);

            // Seal tooltip
            var seal = new SealInstance
            {
                Name = "Kızıl Tempo Çekirdeği",
                Level = 3,
                Category = SealCategory.School,
                TargetJob = 0,
                AttackPowerBonus = 75,
                BossDamagePercent = 12
            };
            var sealTooltip = ItemTooltipFormatter.FormatSeal(seal);
            Assert.Equal("Kızıl Tempo Çekirdeği (Seviye 3)", sealTooltip.Title);
            Assert.Contains("Saldırı Değeri: +75", sealTooltip.BaseStats);
            Assert.Contains("Boss Hasarı: +%12", sealTooltip.BaseStats);
        }

        [Fact]
        public void Market_PurchasingAndEarningsClaim()
        {
            var net = new MockNetworkClient();
            var storage = new StorageController(net);
            var market = new MarketController(net);

            storage.SetCurrencies(5_000_000L, 0);

            var listing1 = new MarketListing
            {
                ListingId = 1,
                SellerName = "PlayerA",
                ItemName = "Dolunay Kılıcı +9",
                PriceYang = 3_000_000L,
                PriceCheque = 0
            };

            var listing2 = new MarketListing
            {
                ListingId = 2,
                SellerName = "PlayerB",
                ItemName = "Siyah Çelik Zırh +9",
                PriceYang = 10_000_000L,
                PriceCheque = 1
            };

            market.SetListings(new[] { listing1, listing2 });

            // Filter test
            var searchResults = market.FilterListings("Dolunay");
            Assert.Single(searchResults);

            // Purchase validation
            Assert.True(market.CanPurchase(listing1, storage));
            Assert.False(market.CanPurchase(listing2, storage)); // Insufficient Yang & Won

            // Sales log & Earnings claim
            market.AddSaleLog(new MarketSaleLog
            {
                LogId = 1,
                ItemName = "Kırmızı İksir(B)",
                EarnedYang = 500_000L,
                EarnedCheque = 0,
                IsClaimed = false
            });

            Assert.Equal(500_000L, market.UnclaimedYang);
            var (claimedYang, claimedCheque) = market.ClaimAllEarnings();
            Assert.Equal(500_000L, claimedYang);
            Assert.Equal(0, market.UnclaimedYang);
        }
    }
}
