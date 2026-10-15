using System;
using System.Collections.Generic;
using System.Text;
using Rokin2.Game;
using Rokin2.Protocol;

namespace Rokin2.UI
{
    public enum ItemRarity
    {
        Common,
        Uncommon,
        Rare,
        Epic,
        Mythic
    }

    public class FormattedTooltip
    {
        public string Title { get; set; } = string.Empty;
        public string RarityColorHex { get; set; } = "#FFFFFF";
        public ItemRarity Rarity { get; set; }
        public List<string> Requirements { get; set; } = new();
        public List<string> BaseStats { get; set; } = new();
        public List<string> Attributes { get; set; } = new();
        public List<string> Sockets { get; set; } = new();
        public List<string> ComparisonDiffs { get; set; } = new();

        public string ToPlainText()
        {
            var sb = new StringBuilder();
            sb.AppendLine(Title);
            foreach (var req in Requirements) sb.AppendLine(req);
            foreach (var stat in BaseStats) sb.AppendLine(stat);
            foreach (var attr in Attributes) sb.AppendLine(attr);
            foreach (var sock in Sockets) sb.AppendLine(sock);
            if (ComparisonDiffs.Count > 0)
            {
                sb.AppendLine("--- Karşılaştırma ---");
                foreach (var diff in ComparisonDiffs) sb.AppendLine(diff);
            }
            return sb.ToString().TrimEnd();
        }
    }

    public static class ItemTooltipFormatter
    {
        public static string GetRarityColor(ItemRarity rarity) => rarity switch
        {
            ItemRarity.Common => "#B0B0B0",
            ItemRarity.Uncommon => "#3DFF7A",
            ItemRarity.Rare => "#45B6FE",
            ItemRarity.Epic => "#BC45FE",
            ItemRarity.Mythic => "#FFAA00",
            _ => "#FFFFFF"
        };

        public static FormattedTooltip FormatItem(string itemName, byte refineLevel, ItemInstance item, ItemInstance? equippedComparison = null)
        {
            var tooltip = new FormattedTooltip();

            // Refine level formatting
            tooltip.Title = refineLevel > 0 ? $"{itemName} +{refineLevel}" : itemName;

            // Rarity determination based on refine and attributes count
            int activeAttrs = 0;
            foreach (var a in item.Attributes)
            {
                if (a.Type != 0 && a.Value != 0) activeAttrs++;
            }

            tooltip.Rarity = activeAttrs switch
            {
                >= 5 => ItemRarity.Mythic,
                >= 3 => ItemRarity.Epic,
                >= 1 => ItemRarity.Rare,
                _ => refineLevel >= 7 ? ItemRarity.Uncommon : ItemRarity.Common
            };
            tooltip.RarityColorHex = GetRarityColor(tooltip.Rarity);

            // Attributes
            for (int i = 0; i < item.Attributes.Length; i++)
            {
                var attr = item.Attributes[i];
                if (attr.Type != 0 && attr.Value != 0)
                {
                    tooltip.Attributes.Add($"Efsun: Tip {attr.Type} +{attr.Value}");
                }
            }

            // Sockets
            for (int i = 0; i < item.Sockets.Length; i++)
            {
                int sock = item.Sockets[i];
                if (sock > 1)
                {
                    tooltip.Sockets.Add($"Yuva {i + 1}: Taş Vnum {sock}");
                }
                else if (sock == 1)
                {
                    tooltip.Sockets.Add($"Yuva {i + 1}: Temiz Yuva");
                }
                else
                {
                    tooltip.Sockets.Add($"Yuva {i + 1}: Boş");
                }
            }

            // Comparison if another item is provided
            if (equippedComparison != null)
            {
                int diffAttrs = activeAttrs;
                int eqAttrs = 0;
                foreach (var a in equippedComparison.Attributes)
                {
                    if (a.Type != 0 && a.Value != 0) eqAttrs++;
                }

                int diff = diffAttrs - eqAttrs;
                if (diff > 0)
                    tooltip.ComparisonDiffs.Add($"+{diff} Fazla Efsun");
                else if (diff < 0)
                    tooltip.ComparisonDiffs.Add($"{diff} Eksik Efsun");
                else
                    tooltip.ComparisonDiffs.Add("Eşit Efsun Sayısı");
            }

            return tooltip;
        }

        public static FormattedTooltip FormatSeal(SealInstance seal)
        {
            var tooltip = new FormattedTooltip
            {
                Title = $"{seal.Name} (Seviye {seal.Level})",
                Rarity = ItemRarity.Epic,
                RarityColorHex = GetRarityColor(ItemRarity.Epic)
            };

            tooltip.Requirements.Add($"Kategori: {seal.Category}");
            string jobText = seal.TargetJob switch
            {
                0 => "Yalnızca Savaşçı",
                1 => "Yalnızca Ninja",
                2 => "Yalnızca Sura",
                3 => "Yalnızca Şaman",
                _ => "Tüm Sınıflar"
            };
            tooltip.Requirements.Add($"Sınıf: {jobText}");

            if (seal.AttackPowerBonus > 0)
                tooltip.BaseStats.Add($"Saldırı Değeri: +{seal.AttackPowerBonus}");
            if (seal.BossDamagePercent > 0)
                tooltip.BaseStats.Add($"Boss Hasarı: +%{seal.BossDamagePercent}");
            if (seal.MetinDamagePercent > 0)
                tooltip.BaseStats.Add($"Metin Hasarı: +%{seal.MetinDamagePercent}");
            if (seal.MaxHpBonus > 0)
                tooltip.BaseStats.Add($"Maksimum HP: +{seal.MaxHpBonus}");
            if (seal.CooldownReductionPercent > 0)
                tooltip.BaseStats.Add($"Bekleme Süresi Azaltma: %{seal.CooldownReductionPercent}");

            return tooltip;
        }
    }
}
