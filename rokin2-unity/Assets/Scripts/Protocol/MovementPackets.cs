using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    public enum MoveFuncType : byte
    {
        Wait = 0,
        Move = 1,
        Attack = 2,
        Combo = 3,
        MobSkill = 4,
        Skill = 0x80
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGMovePacket
    {
        public ushort Header;
        public ushort Length;
        public byte Func;
        public byte Arg;
        public byte Rot;
        public int X;
        public int Y;
        public uint Time;

        public static CGMovePacket Create(MoveFuncType func, byte rot, int x, int y, uint time = 0)
        {
            return new CGMovePacket
            {
                Header = CGHeaders.Move,
                Length = 19,
                Func = (byte)func,
                Arg = 0,
                Rot = rot,
                X = x,
                Y = y,
                Time = time
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCMovePacket
    {
        public ushort Header;
        public ushort Length;
        public byte Func;
        public byte Arg;
        public byte Rot;
        public uint VID;
        public int X;
        public int Y;
        public uint Time;
        public uint Duration;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGSyncPositionElement
    {
        public uint VID;
        public int X;
        public int Y;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCSyncPositionElement
    {
        public uint VID;
        public int X;
        public int Y;
    }
}
