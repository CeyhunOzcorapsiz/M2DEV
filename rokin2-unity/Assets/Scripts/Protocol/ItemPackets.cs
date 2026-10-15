using System;
using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    public enum WindowType : byte
    {
        Reserved = 0,
        Inventory = 1,
        Equipment = 2,
        Safebox = 3,
        Mall = 4,
        DragonSoul = 5,
        Belt = 6
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct ItemPos
    {
        public byte WindowType;
        public ushort Cell;

        public static ItemPos Create(WindowType window, ushort cell)
        {
            return new ItemPos
            {
                WindowType = (byte)window,
                Cell = cell
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct PlayerItemAttribute
    {
        public byte Type;
        public short Value;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGItemUsePacket
    {
        public ushort Header;
        public ushort Length;
        public ItemPos Cell;

        public static CGItemUsePacket Create(ItemPos cell)
        {
            return new CGItemUsePacket
            {
                Header = CGHeaders.ItemUse,
                Length = 7,
                Cell = cell
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGItemMovePacket
    {
        public ushort Header;
        public ushort Length;
        public ItemPos Cell;
        public ItemPos CellTo;
        public byte Count;

        public static CGItemMovePacket Create(ItemPos cell, ItemPos cellTo, byte count = 0)
        {
            return new CGItemMovePacket
            {
                Header = CGHeaders.ItemMove,
                Length = 11,
                Cell = cell,
                CellTo = cellTo,
                Count = count
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGItemPickupPacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;

        public static CGItemPickupPacket Create(uint vid)
        {
            return new CGItemPickupPacket
            {
                Header = CGHeaders.ItemPickup,
                Length = 8,
                VID = vid
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCItemDelPacket
    {
        public ushort Header;
        public ushort Length;
        public ItemPos Pos;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCItemGroundAddPacket
    {
        public ushort Header;
        public ushort Length;
        public int X, Y, Z;
        public uint VID, Vnum;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCItemGroundDelPacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct GCItemOwnershipPacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;
        public fixed byte Name[AuthConstants.CharacterNameMaxLen + 1];

        public string GetName()
        {
            fixed (byte* ptr = Name)
                return PacketFraming.ReadFixedString(new ReadOnlySpan<byte>(ptr, AuthConstants.CharacterNameMaxLen + 1));
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct GCItemSetPacket
    {
        public ushort Header;
        public ushort Length;
        public ItemPos Pos;
        public uint Vnum;
        public byte Count;
        public uint Flags;
        public uint AntiFlags;
        public byte Highlight;
        public fixed int Sockets[3];
        public PlayerItemAttribute Attr0;
        public PlayerItemAttribute Attr1;
        public PlayerItemAttribute Attr2;
        public PlayerItemAttribute Attr3;
        public PlayerItemAttribute Attr4;
        public PlayerItemAttribute Attr5;
        public PlayerItemAttribute Attr6;
    }
}
