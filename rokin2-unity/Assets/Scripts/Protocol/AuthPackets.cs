using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    public static class AuthConstants
    {
        public const int LoginMaxLen = 30;
        public const int PasswdMaxLen = 16;
        public const int CharacterNameMaxLen = 64;
        public const int AccountStatusMaxLen = 8;
        public const int GuildNameMaxLen = 12;
        public const int PlayerPerAccount = 4;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct CGLogin2Packet
    {
        public ushort Header;
        public ushort Length;
        public fixed byte Login[AuthConstants.LoginMaxLen + 1];
        public uint LoginKey;

        public static CGLogin2Packet Create(string username, uint key)
        {
            var p = new CGLogin2Packet
            {
                Header = CGHeaders.Login2,
                Length = (ushort)sizeof(CGLogin2Packet),
                LoginKey = key
            };
            PacketFraming.WriteFixedString(new System.Span<byte>(p.Login, AuthConstants.LoginMaxLen + 1), username);
            return p;
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct CGLogin3Packet
    {
        public ushort Header;
        public ushort Length;
        public fixed byte Login[AuthConstants.LoginMaxLen + 1];
        public fixed byte Passwd[AuthConstants.PasswdMaxLen + 1];

        public static CGLogin3Packet Create(string username, string password)
        {
            var p = new CGLogin3Packet
            {
                Header = CGHeaders.Login3,
                Length = (ushort)sizeof(CGLogin3Packet)
            };
            PacketFraming.WriteFixedString(new System.Span<byte>(p.Login, AuthConstants.LoginMaxLen + 1), username);
            PacketFraming.WriteFixedString(new System.Span<byte>(p.Passwd, AuthConstants.PasswdMaxLen + 1), password);
            return p;
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGPlayerSelectPacket
    {
        public ushort Header;
        public ushort Length;
        public byte Index;

        public static CGPlayerSelectPacket Create(byte index)
        {
            return new CGPlayerSelectPacket
            {
                Header = CGHeaders.CharacterSelect,
                Length = 5,
                Index = index
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGEnterGamePacket
    {
        public ushort Header;
        public ushort Length;

        public static CGEnterGamePacket Create()
        {
            return new CGEnterGamePacket
            {
                Header = CGHeaders.EnterGame,
                Length = 4
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct SimplePlayerData
    {
        public uint ID;
        public fixed byte Name[AuthConstants.CharacterNameMaxLen + 1];
        public byte Job;
        public ushort Level;
        public uint PlayMinutes;
        public byte ST, HT, DX, IQ;
        public ushort MainPart;
        public byte ChangeName;
        public ushort HairPart;
        public fixed byte Dummy[4];
        public int X, Y;
        public uint Addr;
        public ushort Port;
        public byte SkillGroup;

        public string GetName()
        {
            fixed (byte* ptr = Name)
            {
                return PacketFraming.ReadFixedString(new System.ReadOnlySpan<byte>(ptr, AuthConstants.CharacterNameMaxLen + 1));
            }
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct GCLoginSuccessPacket
    {
        public ushort Header;
        public ushort Length;
        public SimplePlayerData Player0;
        public SimplePlayerData Player1;
        public SimplePlayerData Player2;
        public SimplePlayerData Player3;
        public fixed uint GuildID[AuthConstants.PlayerPerAccount];
        public fixed byte GuildName[AuthConstants.PlayerPerAccount * (AuthConstants.GuildNameMaxLen + 1)];
        public uint Handle;
        public uint RandomKey;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct GCLoginFailurePacket
    {
        public ushort Header;
        public ushort Length;
        public fixed byte Status[AuthConstants.AccountStatusMaxLen + 1];

        public string GetStatus()
        {
            fixed (byte* ptr = Status)
            {
                return PacketFraming.ReadFixedString(new System.ReadOnlySpan<byte>(ptr, AuthConstants.AccountStatusMaxLen + 1));
            }
        }
    }
}
