using System;
using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    public enum AttackType : byte
    {
        Normal = 0,
        Skill = 1,
        Combo = 2
    }

    [Flags]
    public enum DamageFlag : byte
    {
        None = 0,
        Normal = 1 << 0,
        Poison = 1 << 1,
        Miss = 1 << 2,
        Block = 1 << 3,
        Penetrate = 1 << 4,
        Critical = 1 << 5
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGUseSkillPacket
    {
        public ushort Header, Length;
        public uint Skill, TargetVID;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGTargetPacket
    {
        public ushort Header;
        public ushort Length;
        public uint TargetVID;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct CGAttackPacket
    {
        public ushort Header;
        public ushort Length;
        public byte Type;
        public uint TargetVID;
        public byte CRCMagicCubeProcPiece;
        public byte CRCMagicCubeFilePiece;

        public static CGAttackPacket Create(uint targetVID, AttackType type = AttackType.Normal)
        {
            return new CGAttackPacket
            {
                Header = CGHeaders.Attack,
                Length = 11,
                Type = (byte)type,
                TargetVID = targetVID,
                CRCMagicCubeProcPiece = 0,
                CRCMagicCubeFilePiece = 0
            };
        }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCDamageInfoPacket
    {
        public ushort Header;
        public ushort Length;
        public uint TargetVID;
        public byte Flag;
        public int Damage;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCDeadPacket
    {
        public ushort Header;
        public ushort Length;
        public uint VID;
    }
}
