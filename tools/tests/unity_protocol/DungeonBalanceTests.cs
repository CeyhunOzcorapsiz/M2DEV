using System;
using Rokin2.Game;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class DungeonBalanceTests
    {
        [Fact]
        public void DungeonDifficulty_ScalingMultipliers_AdhereToK25()
        {
            // Normal
            Assert.Equal(1.0f, DungeonBalanceSystem.GetDamageMultiplier(DungeonDifficulty.Normal));
            Assert.Equal(1.0f, DungeonBalanceSystem.GetEffectiveHpMultiplier(DungeonDifficulty.Normal));

            // Master (Usta)
            Assert.Equal(1.5f, DungeonBalanceSystem.GetDamageMultiplier(DungeonDifficulty.Master));
            Assert.Equal(2.5f, DungeonBalanceSystem.GetEffectiveHpMultiplier(DungeonDifficulty.Master));

            // Legend (Efsane)
            Assert.Equal(2.5f, DungeonBalanceSystem.GetDamageMultiplier(DungeonDifficulty.Legend));
            Assert.InRange(DungeonBalanceSystem.GetEffectiveHpMultiplier(DungeonDifficulty.Legend), 5.99f, 6.01f);
        }

        [Fact]
        public void ClampDifficulty_RestrictsOutOfBoundsValues()
        {
            Assert.Equal(DungeonDifficulty.Normal, DungeonBalanceSystem.ClampDifficulty(0));
            Assert.Equal(DungeonDifficulty.Normal, DungeonBalanceSystem.ClampDifficulty(-5));
            Assert.Equal(DungeonDifficulty.Master, DungeonBalanceSystem.ClampDifficulty(2));
            Assert.Equal(DungeonDifficulty.Legend, DungeonBalanceSystem.ClampDifficulty(3));
            Assert.Equal(DungeonDifficulty.Legend, DungeonBalanceSystem.ClampDifficulty(99));
        }

        [Fact]
        public void ScaleDamage_AccuratelyModulatesCombatValues()
        {
            Assert.Equal(0,DungeonBalanceSystem.ScaleMonsterDamage(0,DungeonDifficulty.Legend));
            Assert.Equal(-1,DungeonBalanceSystem.ScalePlayerDamageTaken(-1,DungeonDifficulty.Legend));
            Assert.Equal(int.MaxValue,DungeonBalanceSystem.ScaleMonsterDamage(int.MaxValue,DungeonDifficulty.Legend));
            int baseDamage = 2000;
            Assert.Equal(2000, DungeonBalanceSystem.ScaleMonsterDamage(baseDamage, DungeonDifficulty.Normal));
            Assert.Equal(3000, DungeonBalanceSystem.ScaleMonsterDamage(baseDamage, DungeonDifficulty.Master));
            Assert.Equal(5000, DungeonBalanceSystem.ScaleMonsterDamage(baseDamage, DungeonDifficulty.Legend));

            int playerHit = 10000;
            Assert.Equal(10000, DungeonBalanceSystem.ScalePlayerDamageTaken(playerHit, DungeonDifficulty.Normal));
            Assert.Equal(4000, DungeonBalanceSystem.ScalePlayerDamageTaken(playerHit, DungeonDifficulty.Master));
            Assert.Equal(1667, DungeonBalanceSystem.ScalePlayerDamageTaken(playerHit, DungeonDifficulty.Legend));
        }
    }
}
