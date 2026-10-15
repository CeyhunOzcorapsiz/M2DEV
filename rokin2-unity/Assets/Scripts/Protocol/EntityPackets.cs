using System;
using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    public enum CharacterType : byte
    {
        Monster = 0,
        NPC = 1,
        Stone = 2,
        Warp = 3,
        Door = 4,
        Building = 5,
        Player = 6,
        PolymorphPlayer = 7,
        Horse = 8,
        Goto = 9
    }

    [Flags]
    public enum CharacterState : byte
    {
        Dead = 1 << 0,
        Spawn = 1 << 1,
        Gungon = 1 << 2,
        Killer = 1 << 3,
        Party = 1 << 4
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct GCMainCharacterPacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;
        public ushort RaceNum;
        public fixed byte Name[AuthConstants.CharacterNameMaxLen + 1];
        public fixed byte MusicName[25];
        public float MusicVolume;
        public int X, Y, Z;
        public byte Empire, SkillGroup;

        public string GetName()
        {
            fixed (byte* ptr = Name)
                return PacketFraming.ReadFixedString(new ReadOnlySpan<byte>(ptr, AuthConstants.CharacterNameMaxLen + 1));
        }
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
