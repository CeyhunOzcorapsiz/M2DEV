using System;
using System.Collections.Generic;
using System.Linq;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public class SealInstance
    {
        public uint Vnum { get; set; }
        public string Name { get; set; } = string.Empty;
        public SealCategory Category { get; set; }
        public byte TargetJob { get; set; } // 0: Warrior, 1: Ninja, 2: Sura, 3: Shaman, 0xFF: All
        public byte Level { get; set; } = 1;
        public int AttackPowerBonus { get; set; }
        public int BossDamagePercent { get; set; }
        public int MetinDamagePercent { get; set; }
        public int MaxHpBonus { get; set; }
        public int CooldownReductionPercent { get; set; }
    }

    public class SealResonanceBonuses
    {
        public int TotalAttackPower { get; set; }
        public int TotalBossDamagePercent { get; set; }
        public int TotalMetinDamagePercent { get; set; }
        public int TotalMaxHp { get; set; }
        public int TotalCooldownReduction { get; set; }
    }

    public class SealVaultSystem
    {
        public const byte SlotCount = SealVaultConstants.SlotCount; // 14
        private readonly INetworkClient _network;
        private readonly SealInstance?[] _slots = new SealInstance?[SlotCount];
        private uint _sequence = 1;

        public uint DustBalance { get; private set; }
        public byte CharacterJob { get; set; } = 0; // Default: Warrior

        public event Action? OnSealVaultUpdated;

        public SealVaultSystem(INetworkClient network)
        {
            _network = network;
        }

        public SealInstance? GetSlot(byte slotIndex)
        {
            if (slotIndex >= SlotCount) return null;
            return _slots[slotIndex];
        }

        public void SetDust(uint dust)
        {
            DustBalance = dust;
            OnSealVaultUpdated?.Invoke();
        }

        public SealCategory GetAllowedCategoryForSlot(byte slotIndex)
        {
            if (slotIndex == 0) return SealCategory.School;
            if (slotIndex >= 1 && slotIndex <= 3) return SealCategory.Oath;
            if (slotIndex >= 4 && slotIndex <= 7) return SealCategory.Memory;
            return SealCategory.Companion;
        }

        public SealStatus CanEquipSeal(byte slotIndex, SealInstance seal)
        {
            if (slotIndex >= SlotCount)
                return SealStatus.SlotLocked;

            // Category match check
            SealCategory allowed = GetAllowedCategoryForSlot(slotIndex);
            if (seal.Category != allowed)
                return SealStatus.WrongSlot;

            // Class match check for School seals
            if (seal.Category == SealCategory.School && seal.TargetJob != 0xFF && seal.TargetJob != CharacterJob)
                return SealStatus.WrongClass;

            // Duplicate seal check
            for (byte i = 0; i < SlotCount; i++)
            {
                if (i != slotIndex && _slots[i] != null && _slots[i]!.Vnum == seal.Vnum)
                    return SealStatus.DuplicateSeal;
            }

            // Core check: Slot 0 is the only core slot
            if (slotIndex != 0 && seal.Category == SealCategory.School)
                return SealStatus.SecondCore;

            return SealStatus.Ok;
        }

        public bool EquipSealLocally(byte slotIndex, SealInstance seal)
        {
            SealStatus status = CanEquipSeal(slotIndex, seal);
            if (status != SealStatus.Ok)
                return false;

            _slots[slotIndex] = seal;
            OnSealVaultUpdated?.Invoke();
            return true;
        }

        public bool UnequipSealLocally(byte slotIndex)
        {
            if (slotIndex >= SlotCount || _slots[slotIndex] == null)
                return false;

            _slots[slotIndex] = null;
            OnSealVaultUpdated?.Invoke();
            return true;
        }

        public void SendEquipRequest(ushort inventoryCell, byte targetSlot)
        {
            var req = SealVaultRequest.CreateEquip(++_sequence, inventoryCell, targetSlot);
            byte[] raw = PacketFraming.SerializeStruct(SealVaultConstants.CGHeader, in req);
            _network.SendRaw(raw);
        }

        public void SendUnequipRequest(byte targetSlot)
        {
            var req = SealVaultRequest.CreateUnequip(++_sequence, targetSlot);
            byte[] raw = PacketFraming.SerializeStruct(SealVaultConstants.CGHeader, in req);
            _network.SendRaw(raw);
        }

        public SealResonanceBonuses CalculateResonance()
        {
            var bonuses = new SealResonanceBonuses();
            for (byte i = 0; i < SlotCount; i++)
            {
                var seal = _slots[i];
                if (seal != null)
                {
                    bonuses.TotalAttackPower += seal.AttackPowerBonus;
                    bonuses.TotalBossDamagePercent += seal.BossDamagePercent;
                    bonuses.TotalMetinDamagePercent += seal.MetinDamagePercent;
                    bonuses.TotalMaxHp += seal.MaxHpBonus;
                    bonuses.TotalCooldownReduction += seal.CooldownReductionPercent;
                }
            }
            return bonuses;
        }
    }
}
