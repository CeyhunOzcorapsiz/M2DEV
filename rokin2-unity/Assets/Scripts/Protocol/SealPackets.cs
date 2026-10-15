using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    public static class SealVaultConstants
    {
        public const ushort CGHeader = 0x0360;
        public const ushort GCHeader = 0x0361;
        public const byte SlotCount = 14;
    }

    public enum SealCategory : byte
    {
        School = 0,
        Oath = 1,
        Memory = 2,
        Companion = 3
    }

    public enum SealAction : byte
    {
        Equip = 1,
        Unequip = 2
    }

    public enum SealStatus : byte
    {
        Ok = 0,
        Busy = 1,
        Invalid = 2,
        WrongSlot = 3,
        WrongClass = 4,
        DuplicateSeal = 5,
        SecondCore = 6,
        SecondHeavyOath = 7,
        SlotLocked = 8,
        Full = 9,
        MaxLevel = 10,
        NoDust = 11,
        NoYang = 12,
        Locked = 13
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct SealVaultRequest
    {
        public ushort Header;
        public ushort Length;
        public uint Sequence;
        public byte Action;
        public ushort Cell;
        public byte Slot;

        public static SealVaultRequest CreateEquip(uint seq, ushort cell, byte slot)
        {
            return new SealVaultRequest
            {
                Header = SealVaultConstants.CGHeader,
                Length = 12,
                Sequence = seq,
                Action = (byte)SealAction.Equip,
                Cell = cell,
                Slot = slot
            };
        }

        public static SealVaultRequest CreateUnequip(uint seq, byte slot)
        {
            return new SealVaultRequest
            {
                Header = SealVaultConstants.CGHeader,
                Length = 12,
                Sequence = seq,
                Action = (byte)SealAction.Unequip,
                Cell = 0,
                Slot = slot
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct SealVaultResult
    {
        public ushort Header;
        public ushort Length;
        public uint Sequence;
        public byte Action;
        public byte Status;
        public byte Slot;
    }
}
