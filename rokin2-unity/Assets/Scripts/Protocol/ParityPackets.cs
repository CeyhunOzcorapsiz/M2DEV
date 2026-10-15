using System;
using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    // ============================================================================
    // Mailbox Protocol (CG: 0x0340, GC: 0x0341)
    // Matches m2dev-server-src/src/common/mailbox.h
    // ============================================================================
    public static class MailboxConstants
    {
        public const ushort CGHeader = 0x0340;
        public const ushort GCHeader = 0x0341;
        public const byte MaxRows = 30;
    }

    public enum MailboxAction : byte
    {
        List = 0,
        Claim = 1
    }

    public enum MailboxKind : byte
    {
        System = 1,
        FullInventory = 2,
        ShopReturn = 3,
        Gm = 4,
        BattlePass = 5
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct MailboxAttribute
    {
        public byte Type;
        public short Value;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct MailboxRow
    {
        public uint Id;
        public uint Vnum;
        public uint Amount;
        public fixed int Sockets[3];
        public MailboxAttribute Attr0;
        public MailboxAttribute Attr1;
        public MailboxAttribute Attr2;
        public MailboxAttribute Attr3;
        public MailboxAttribute Attr4;
        public MailboxAttribute Attr5;
        public MailboxAttribute Attr6;
        public byte Size;
        public byte Kind;
        public uint Created;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGMailboxRequest
    {
        public ushort Header;
        public ushort Length;
        public uint Sequence;
        public byte Action;
        public uint Mail;
        public uint Cursor;

        public static CGMailboxRequest CreateList(uint seq, uint cursor = 0)
        {
            return new CGMailboxRequest
            {
                Header = MailboxConstants.CGHeader,
                Length = 17,
                Sequence = seq,
                Action = (byte)MailboxAction.List,
                Mail = 0,
                Cursor = cursor
            };
        }

        public static CGMailboxRequest CreateClaim(uint seq, uint mailId)
        {
            return new CGMailboxRequest
            {
                Header = MailboxConstants.CGHeader,
                Length = 17,
                Sequence = seq,
                Action = (byte)MailboxAction.Claim,
                Mail = mailId,
                Cursor = 0
            };
        }
    }

    // ============================================================================
    // Dungeon Flow Protocol (GC: 0x03A0)
    // Matches m2dev-server-src/src/common/dungeon_flow.h
    // ============================================================================
    public static class DungeonFlowConstants
    {
        public const ushort GCHeader = 0x03A0;
    }

    public enum DungeonGoalKind : byte
    {
        NoGoal = 0,
        Monsters = 1,
        Stones = 2,
        Bosses = 3
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCDungeonHudPacket
    {
        public ushort Header;
        public ushort Length;
        public byte Stage;
        public byte Kind;
        public ushort Progress;
        public ushort Target;
        public ushort ElapsedSec;
        public ushort LimitSec;
        public byte Cleared;

        public bool IsCleared => Cleared != 0;
        public DungeonGoalKind GoalKind => (DungeonGoalKind)Kind;

        public float CompletionRatio => Target > 0 ? Math.Clamp((float)Progress / Target, 0.0f, 1.0f) : 0.0f;
        public int RemainingSec => Math.Max(0, (int)LimitSec - (int)ElapsedSec);
    }

    // ============================================================================
    // Material Storage Protocol (CG: 0x0320, GC: 0x0321)
    // Matches m2dev-server-src/src/common/material_storage.h
    // ============================================================================
    public static class MaterialStorageConstants
    {
        public const ushort CGHeader = 0x0320;
        public const ushort GCHeader = 0x0321;
        public const ushort CapacityPerTab = 45;
    }

    public enum MaterialCategory : byte
    {
        Upgrade = 0,
        Book = 1,
        Stone = 2,
        General = 3
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGMaterialStorageRequest
    {
        public ushort Header, Length;
        public uint Sequence;
        public byte Action;
        public ushort Cell;
        public uint Vnum;
        public ushort Amount;
        public uint Cursor;
        public static CGMaterialStorageRequest CreateList(uint seq, uint cursor=0) => new()
            { Header=MaterialStorageConstants.CGHeader, Length=21, Sequence=seq, Cursor=cursor };
        // Production deposits the entire stack from this inventory cell.
        public static CGMaterialStorageRequest CreateDeposit(uint seq, ushort invCell) => new()
            { Header=MaterialStorageConstants.CGHeader, Length=21, Sequence=seq, Action=1, Cell=invCell };
        // Production chooses the destination cell, and addresses materials by vnum.
        public static CGMaterialStorageRequest CreateWithdraw(uint seq, uint vnum, ushort count) => new()
            { Header=MaterialStorageConstants.CGHeader, Length=21, Sequence=seq, Action=2, Vnum=vnum, Amount=count };
    }

    // ============================================================================
    // Account Storage (Shared Safebox) Protocol (CG: 0x0330, GC: 0x0331)
    // Matches m2dev-server-src/src/common/account_storage.h
    // ============================================================================
    public static class AccountStorageConstants
    {
        public const ushort CGHeader = 0x0330;
        public const ushort GCHeader = 0x0331;
        public const ushort Capacity = 180;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGAccountStorageRequest
    {
        public ushort Header, Length;
        public uint Sequence;
        public byte Action;
        public ushort Cell;
        public uint Item, Cursor;
        public static CGAccountStorageRequest CreateList(uint seq, uint cursor=0) => new()
            { Header=AccountStorageConstants.CGHeader, Length=19, Sequence=seq, Cursor=cursor };
        public static CGAccountStorageRequest CreateDeposit(uint seq, ushort invCell) => new()
            { Header=AccountStorageConstants.CGHeader, Length=19, Sequence=seq, Action=1, Cell=invCell };
        public static CGAccountStorageRequest CreateWithdraw(uint seq, uint itemId) => new()
            { Header=AccountStorageConstants.CGHeader, Length=19, Sequence=seq, Action=2, Item=itemId };
    }
}
