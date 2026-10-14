#pragma once
#include <cstdint>
// Hatıralar (Revizyon 05, K10 + K22): the first kill of a boss family unlocks a Memory for the
// whole account; a character wears up to four. Each Memory gives one theme passive in two parts
// (strength against the boss's kin + a resistance of its theme). Tiers Normal/Usta/Efsane are
// earned on the matching difficulty (only Normal exists until K17 difficulty tiers ship).
// Not items, not tradable, no gamble. Values are K22 proposals, tuned with live data.
namespace Memory {
#ifdef ENABLE_MEMORIES
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x03D0,GCHeader=0x03D1;
constexpr uint8_t Count=16,Slots=4,Tiers=3,NoMemory=0xFF;
// Point ids mirror game/char.h EPointTypes (kept numeric so the header stays shared with tests).
enum Pt:uint8_t {AttHuman=43,AttAnimal=44,AttOrc=45,AttMilgyo=46,AttUndead=47,AttDevil=48,AttInsect=49,AttFire=50,AttIce=51,
                 AttDesert=52,AttMonster=53,ResistFire=75,ResistElec=76,ResistMagic=77,ResistWind=78,PoisonReduce=81,
                 ResistNormal=99,ResistIce=133,ResistEarth=134,ResistDark=135,ResistCritical=136,ResistPenetrate=137};
struct Def {const char* key;uint32_t bosses[8];uint8_t pointA;uint8_t valueA[Tiers];uint8_t pointB;uint8_t valueB[Tiers];};
constexpr Def Table[Count]={
    {"ork_reisi",      {691,692,693},                 AttOrc,      {4,6,8}, ResistNormal,   {1,2,3}},
    {"golge_lider",    {791,792,793,794,795,796},     AttMilgyo,   {4,6,8}, ResistDark,     {3,5,8}},
    {"veba_tasiyici",  {993},                         AttInsect,   {4,6,8}, PoisonReduce,   {10,15,20}},
    {"seytan_kral",    {1091,1092,1093,1094,1095,1096},AttDevil,   {4,6,8}, ResistDark,     {3,5,8}},
    {"buz_cadisi",     {1191,1192},                   AttIce,      {4,6,8}, ResistIce,      {3,5,8}},
    {"kaplan_hayaleti",{1304,1306,1307,1308,1309,1334},AttUndead,  {4,6,8}, ResistWind,     {3,5,8}},
    {"dokuz_kuyruk",   {1901,1902,1903,1904,1905,1906},AttAnimal,  {4,6,8}, ResistMagic,    {2,3,5}},
    {"orumcek_kralice",{2091,2092,2093,2094},         AttInsect,   {4,6,8}, PoisonReduce,   {10,15,20}},
    {"dev_kaplumbaga", {2191,2192},                   AttDesert,   {4,6,8}, ResistEarth,    {3,5,8}},
    {"alev_kral",      {2206,2207},                   AttFire,     {4,6,8}, ResistFire,     {3,5,8}},
    {"kizil_ejderha",  {2291},                        AttMonster,  {2,3,4}, ResistCritical, {2,3,5}},
    {"hayalet_agac",   {2306,2307},                   AttUndead,   {4,6,8}, ResistElec,     {3,5,8}},
    {"generaller",     {2492,2493,2495},              AttMonster,  {2,3,4}, ResistPenetrate,{2,3,5}},
    {"azrael",         {2591,2595,2597,2598},         AttDevil,    {4,6,8}, ResistElec,     {3,5,8}},
    {"gnoll_lordu",    {3090,3091},                   AttAnimal,   {4,6,8}, ResistNormal,   {1,2,3}},
    {"devler",         {3190,3191,3290},              AttMonster,  {2,3,4}, ResistMagic,    {2,3,5}},
};
// Memory index of a boss vnum, or NoMemory.
constexpr uint8_t OfBoss(uint32_t vnum){
    for(uint8_t i=0;i<Count;++i)for(uint32_t b:Table[i].bosses)if(b && b==vnum)return i;
    return NoMemory;
}
// tiers: 2 bits per memory (0 locked, 1 Normal, 2 Usta, 3 Efsane).
constexpr uint8_t TierOf(uint32_t tiers,uint8_t memory){return memory<Count?uint8_t((tiers>>(memory*2))&3):0;}
constexpr uint32_t WithTier(uint32_t tiers,uint8_t memory,uint8_t tier){
    return memory<Count && tier>TierOf(tiers,memory)?(tiers&~(3u<<(memory*2)))|(uint32_t(tier&3)<<(memory*2)):tiers;
}
enum Action:uint8_t {List=1,Equip=2,Unequip=3};
enum Status:uint8_t {Ok=0,Busy,Invalid,Locked,Duplicate,NotLoaded};
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List,slot=0,memory=NoMemory;};
struct Info {uint16_t header=GCHeader,length=sizeof(Info);uint32_t sequence=0;uint8_t status=Invalid;uint32_t tiers=0;uint8_t slots[Slots]={NoMemory,NoMemory,NoMemory,NoMemory};};
#pragma pack(pop)
static_assert(sizeof(Request)==11 && sizeof(Info)==17,"Memory wire layout");
inline bool Valid(const Request& r){
    return r.header==CGHeader && r.length==sizeof(r) && r.sequence && r.action>=List && r.action<=Unequip && r.slot<Slots &&
        (r.action!=Equip || r.memory<Count);
}
}
