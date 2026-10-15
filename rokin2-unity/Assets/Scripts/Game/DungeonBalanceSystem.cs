using System;

namespace Rokin2.Game
{
    public enum DungeonDifficulty : byte
    {
        Normal = 1,
        Master = 2,
        Legend = 3
    }

    public enum CombatRole
    {
        MobileBurst,
        TankMitigation,
        AreaCleave,
        SupportHealer
    }

    // Display/tooltip preview only. The authoritative C++ server applies damage.
    public static class DungeonBalanceSystem
    {
        // K25 scaling constants matching common/dungeon_flow.h
        public static readonly int[] MonsterDamageBps = { 10000, 10000, 15000, 25000 };
        public static readonly int[] MonsterTakenBps = { 10000, 10000, 4000, 1667 };

        public static DungeonDifficulty ClampDifficulty(int d)
        {
            if (d < (int)DungeonDifficulty.Normal) return DungeonDifficulty.Normal;
            if (d > (int)DungeonDifficulty.Legend) return DungeonDifficulty.Legend;
            return (DungeonDifficulty)d;
        }

        public static float GetDamageMultiplier(DungeonDifficulty difficulty)
        {
            int index = (int)ClampDifficulty((int)difficulty);
            return MonsterDamageBps[index] / 10000.0f;
        }

        public static float GetEffectiveHpMultiplier(DungeonDifficulty difficulty)
        {
            int index = (int)ClampDifficulty((int)difficulty);
            return 10000.0f / MonsterTakenBps[index];
        }

        public static int ScaleMonsterDamage(int baseDamage, DungeonDifficulty difficulty)
        {
            if(baseDamage<=0) return baseDamage;
            int bps = MonsterDamageBps[(int)ClampDifficulty((int)difficulty)];
            long scaled = (long)baseDamage * bps / 10000;
            return (int)Math.Clamp(scaled, 1, int.MaxValue);
        }

        public static int ScalePlayerDamageTaken(int playerHit, DungeonDifficulty difficulty)
        {
            if(playerHit<=0) return playerHit;
            int bps = MonsterTakenBps[(int)ClampDifficulty((int)difficulty)];
            long dealt = (long)playerHit * bps / 10000;
            return (int)Math.Clamp(dealt, 1, int.MaxValue);
        }
    }
}
