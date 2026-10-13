#pragma once
#include <cstdint>
// Zanaat Rotası (Revizyon 07, K14): an upgrade never breaks or downgrades the item.
// A failed attempt still costs its materials and yang and adds İlerleme Puanı (progress)
// equal to the attempt's success chance; at 100 the next attempt for that step is guaranteed.
namespace CraftRoute {
#ifdef ENABLE_CRAFT_ROUTE
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr int32_t PityFull=100;
constexpr uint8_t MaxStep=10;               // refine steps 0..9 today; +10 reserved for Isıl İşlem 10
// Progress gained by one failed attempt: the attempt's own success chance, at least 1.
constexpr int32_t PityGain(int32_t successPercent){return successPercent<1?1:successPercent>PityFull?PityFull:successPercent;}
constexpr bool Guaranteed(int32_t pity){return pity>=PityFull;}
constexpr int32_t AfterFailure(int32_t pity,int32_t successPercent){
    const int32_t next=(pity<0?0:pity)+PityGain(successPercent);
    return next>PityFull?PityFull:next;
}
// Worst case number of attempts for a step: failures until the bar fills, plus the guaranteed one.
constexpr int32_t WorstCaseAttempts(int32_t successPercent){
    int32_t pity=0,n=0;
    while(!Guaranteed(pity)){pity=AfterFailure(pity,successPercent);++n;}
    return n+1;
}
// Quest flag that stores the progress of one refine step (per character, survives relog and channel change).
inline void FlagName(char* out,unsigned size,unsigned step){
    static const char* names[MaxStep]={"craft_route.pity_0","craft_route.pity_1","craft_route.pity_2","craft_route.pity_3","craft_route.pity_4",
                                       "craft_route.pity_5","craft_route.pity_6","craft_route.pity_7","craft_route.pity_8","craft_route.pity_9"};
    const char* n=names[step<MaxStep?step:MaxStep-1];
    unsigned i=0;for(;n[i] && i+1<size;++i)out[i]=n[i];
    if(size)out[i]=0;
}
}
