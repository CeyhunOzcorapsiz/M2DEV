#pragma once
#include <cstdint>
// C2 Kadim Geçitler: a private copy of a real hunting map, run on the K17 stage HUD: clear a
// number of the region's own monsters, then its boss, within the time limit. Ten tiers per
// region (clearing one opens the next); tiers 4-7 run at K25 Usta, 8-10 at Efsane. Two weekly
// mutators (by server week) change count, time, difficulty or reward. Entry costs Seal Dust
// and Yang; the reward only slightly exceeds the cost, so the main gain is the run's drops.
namespace AncientPortals {
#ifdef ENABLE_ANCIENT_PORTALS
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0D31,GCHeader=0x0D32;
constexpr uint8_t MaxTier=10;
constexpr uint32_t DustVnum=59000;
constexpr uint32_t StartCooldownSec=60;
constexpr uint16_t BaseLimitSec=600,EndSeconds=20;
struct Region {long map;int minLevel;uint32_t pawns[6];uint32_t boss;const char* nameTr;};
// Monsters and bosses are the ones the server spawns on each map (regen.txt / boss.txt).
constexpr Region Regions[]={
    {64,35,{632,633,631,702,634,701},691,"Kızıl Vadi Geçidi"},
    {63,35,{2103,2102,2001,2002,2003,2104},591,"Kum Fırtınası Geçidi"},
    {61,60,{1105,1106,902,1104,1171,1103},1901,"Ebedi Kar Geçidi"},
    {62,65,{2201,2203,2202,2204,2205,2201},2206,"Kor Diyarı Geçidi"},
    {304,95,{3702,3552,3102,3701,3703,3553},3591,"Gök Gürültüsü Geçidi"},
};
constexpr uint8_t RegionCount=sizeof(Regions)/sizeof(Regions[0]);
enum Mutator:uint8_t {Crowd=0,Haste=1,HeavyBlows=2,Bounty=3,LongBreath=4,MutatorCount=5};
constexpr const char* MutatorNamesTr[MutatorCount]={"Kalabalık","Acele","Ağır Darbe","Bereket","Uzun Nefes"};
// Two different mutators each week (weeks start on Monday, server time).
constexpr uint8_t WeeklyMutator(int week,uint8_t slot){
    const int w=week<0?-week:week;
    return uint8_t(slot==0?w%MutatorCount:(w+2)%MutatorCount);
}
constexpr bool Has(int week,uint8_t m){return WeeklyMutator(week,0)==m || WeeklyMutator(week,1)==m;}
constexpr uint8_t DifficultyFor(uint8_t tier,int week){
    const int base=tier<=3?1:tier<=7?2:3;
    const int d=base+(Has(week,HeavyBlows)?1:0);
    return uint8_t(d>3?3:d);
}
constexpr int MonstersFor(uint8_t tier,int week){
    const int n=40+6*tier;
    return Has(week,Crowd)?n*14/10:n;
}
constexpr int LimitFor(int week){
    const bool haste=Has(week,Haste),breath=Has(week,LongBreath);   // both in one week cancel out
    return haste==breath?BaseLimitSec:haste?BaseLimitSec*3/4:BaseLimitSec*13/10;
}
constexpr int64_t CostYang(uint8_t tier){return 25000LL*tier;}
constexpr uint16_t CostDust(uint8_t tier){return uint16_t(5*tier);}
constexpr int64_t RewardYang(uint8_t tier,int week){const int64_t y=30000LL*tier;return Has(week,Bounty)?y*3/2:y;}
constexpr uint16_t RewardDust(uint8_t tier,int week,bool firstClear){
    const int d=10*tier+(firstClear?10*tier:0);
    return uint16_t(Has(week,Bounty)?d*3/2:d);
}
enum Action:uint8_t {List=1,Start=2};
enum Status:uint8_t {Ok=0,Invalid,LowLevel,NotLeader,InDungeon,Locked,NoDust,NoYang,NoMap,Cooldown,Failed};
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List,region=0,tier=1;};
struct Info {uint16_t header=GCHeader,length=sizeof(Info);uint32_t sequence=0;uint8_t action=List,status=Ok;uint8_t mutators[2]{};uint8_t cleared[RegionCount]{};};
#pragma pack(pop)
static_assert(sizeof(Request)==11 && sizeof(Info)==12+RegionCount,"Ancient portals wire layout");
inline bool Valid(const Request& r){
    if(r.header!=CGHeader || r.length!=sizeof(r) || !r.sequence)return false;
    if(r.action==List)return r.region==0 && r.tier==1;
    return r.action==Start && r.region<RegionCount && r.tier>=1 && r.tier<=MaxTier;
}
}
