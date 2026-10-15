using System;
using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    public enum CharacterType : byte
    {
        Player = 0,
        NPC = 1,
        Monster = 2,
        Warp = 3,
        Pet = 4
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCCharacterAddPacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;
        public float Angle;
        public int X;
        public int Y;
        public int Z;
        public byte Type;
        public ushort RaceNum;
        public byte MovingSpeed;
        public byte AttackSpeed;
        public byte StateFlag;
        public uint AffectFlag0;
        public uint AffectFlag1;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct GCCharacterAdditionalInfoPacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;
        public fixed byte Name[AuthConstants.CharacterNameMaxLen + 1];
        public fixed ushort Parts[4]; // Armor, Weapon, Head, Hair
        public byte Empire;
        public uint GuildID;
        public uint Level;
        public short Alignment;
        public byte PKMode;
        public uint MountVnum;

        public string GetName()
        {
            fixed (byte* ptr = Name)
            {
                return PacketFraming.ReadFixedString(new ReadOnlySpan<byte>(ptr, AuthConstants.CharacterNameMaxLen + 1));
            }
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCCharacterDeletePacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;
    }
}
