#pragma once
#include <cstdint>
// K27 (Claude proposal): where the overhaul goods come from in normal play. Rolled on the server
// for the killer when a monster dies; never shown as a gamble (fixed, documented chances).
//   - metin stones: Seal Dust every time, sometimes a mark draft
//   - normal monsters near the killer's level: a little Seal Dust
//   - bosses: a seal of the killer's own subclass, oaths, drafts, ink, companion roles
//   - KING bosses in Usta/Efsane dungeons: Ustalık Yazıtı (K6 "heroic dungeon" source)
namespace SealDrops {
#ifdef ENABLE_SEAL_DROPS
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint32_t Dust=59000,SealBase=205000,OathBase=205200,CompanionBase=205300,DraftBase=205500,Ink=205510,Inscription=205520;
constexpr uint8_t NormalOaths=8,HeavyOaths=3,CompanionRoles=4;
enum Source:uint8_t {Ignore=0,Monster,Stone,Boss,King};
// Chances in 1/10000.
struct Rates {uint16_t dust,draft,seal,oath,heavyOath,ink,companion,inscription;uint8_t dustMin,dustMax;};
constexpr Rates Table[5]={
    {0,0,0,0,0,0,0,0,0,0},
    {300,0,0,0,0,0,0,0,1,2},              // monster within 15 levels: 3% for 1-2 dust
    {10000,1000,0,0,0,0,0,0,3,8},         // metin: 3-8 dust, 10% draft
    {10000,1500,2500,1500,0,500,500,0,5,15},  // boss: 25% own-subclass seal, 15% oath, 15% draft, 5% ink, 5% role
    {10000,2500,4000,2000,800,1000,800,500,10,30}, // king boss: richer; inscription only in Usta/Efsane
};
constexpr Source Classify(bool stone,uint8_t rank,int levelGap){
    // rank: MOB_RANK_* (0 pawn .. 4 boss, 5 king)
    return stone?Stone:rank>=5?King:rank>=4?Boss:(levelGap>=-15 && levelGap<=30)?Monster:Ignore;
}
// A seal of the killer's subclass: 1 in 6 is the school core, otherwise one of five supports.
constexpr uint32_t SealFor(uint8_t job,uint8_t group,uint32_t r1,uint32_t r2){
    const uint32_t school=job*4u+(group-1u)*2u+(r1&1u);
    const uint32_t role=(r2%6u==0u)?0u:1u+(r2%5u);
    return SealBase+school*10u+role;
}
constexpr bool CanRollSeal(uint8_t job,uint8_t group){return job<4 && group>=1 && group<=2;}
}
