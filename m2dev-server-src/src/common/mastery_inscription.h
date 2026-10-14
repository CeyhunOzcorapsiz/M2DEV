#pragma once
#include <cstdint>
// Ustalık Yazıtı (Revizyon 06, K6): no roll; +2 skill levels for every skill of the subclass,
// applied once together with other level bonuses, effective level capped at 50. Stored skill
// levels stay at most 40; only the power computation sees the effective level.
namespace Mastery {
#ifdef ENABLE_MASTERY_INSCRIPTION
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr int StoredCap=40,EffectiveCap=50,Bonus=2;
constexpr uint32_t InscriptionVnum=205520;
constexpr int Effective(int level,int bonus){
    if(level<=0)return level;                       // an unlearned skill never gains power
    const int e=level+(bonus<0?0:bonus);
    return e>EffectiveCap?EffectiveCap:e;
}
// Power above level 40 continues the last step of the class table (never shrinks, never jumps).
constexpr int ExtendedPower(int power39,int power40,int effective){
    if(effective<=StoredCap)return power40;
    const int step=power40-power39>1?power40-power39:1;
    return power40+(effective-StoredCap)*step;
}
// Quest flag holding the bonus of one subclass (job 0..3, skill group 1..2).
inline const char* FlagName(int job,int group){
    static const char* names[8]={"mastery.inscription_0_1","mastery.inscription_0_2","mastery.inscription_1_1","mastery.inscription_1_2",
                                 "mastery.inscription_2_1","mastery.inscription_2_2","mastery.inscription_3_1","mastery.inscription_3_2"};
    if(job<0||job>3||group<1||group>2)return nullptr;
    return names[job*2+group-1];
}
}
