#pragma once
#include <cstdint>
// Başarımlar (Revizyon 10, K26): long-term goals counted by the server. Rewards never give power:
// achievement points, Seal Dust and mark drafts (tradable raw goods, K21) delivered by mail.
namespace Achievement {
#ifdef ENABLE_ACHIEVEMENTS
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x03E0,GCHeader=0x03E1;
enum Counter:uint8_t {Monsters=0,Bosses,Stones,DungeonStages,SealFeeds,MarksStamped,Refines,Contracts,Memories,CounterCount};
struct Def {Counter counter;uint32_t target;uint16_t points;uint32_t rewardVnum;uint8_t rewardCount;const char* key;};
constexpr uint32_t Dust=59000,DraftPower=205500,DraftRhythm=205501,DraftArea=205502,DraftFocus=205503,Ink=205510;
constexpr Def Table[]={
    {Monsters,1000,5,Dust,20,"avci_1"},       {Monsters,10000,10,Dust,60,"avci_2"},       {Monsters,100000,25,DraftPower,2,"avci_3"},
    {Bosses,10,5,Dust,30,"boss_1"},           {Bosses,100,15,DraftFocus,1,"boss_2"},      {Bosses,1000,30,Ink,2,"boss_3"},
    {Stones,50,5,Dust,20,"metin_1"},          {Stones,500,10,Dust,60,"metin_2"},          {Stones,5000,25,DraftArea,2,"metin_3"},
    {DungeonStages,10,5,Dust,30,"zindan_1"},  {DungeonStages,100,15,DraftRhythm,1,"zindan_2"},{DungeonStages,1000,30,Ink,2,"zindan_3"},
    {SealFeeds,5,5,Dust,30,"besleme_1"},      {SealFeeds,50,15,DraftFocus,1,"besleme_2"},
    {MarksStamped,3,5,Dust,30,"damga_1"},     {MarksStamped,30,15,Ink,1,"damga_2"},
    {Refines,10,5,Dust,20,"demirci_1"},       {Refines,200,15,Dust,100,"demirci_2"},
    {Contracts,5,5,Dust,30,"sozlesme_1"},     {Contracts,100,20,DraftPower,1,"sozlesme_2"},
    {Memories,1,5,Dust,30,"hatira_1"},        {Memories,8,15,DraftArea,1,"hatira_2"},     {Memories,16,40,Ink,3,"hatira_3"},
};
constexpr uint8_t Count=sizeof(Table)/sizeof(Table[0]);
static_assert(Count<=32,"claimed mask is 32 bits");
constexpr bool Reached(const uint32_t* counters,uint8_t i){return i<Count && counters[Table[i].counter]>=Table[i].target;}
constexpr uint32_t Saturate(uint32_t v,uint32_t add){return v>0xFFFFFFFFu-add?0xFFFFFFFFu:v+add;}
enum Action:uint8_t {List=1,Claim=2};
enum Status:uint8_t {Ok=0,Invalid,NotReached,Claimed};
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List,index=0;};
struct Info {uint16_t header=GCHeader,length=sizeof(Info);uint32_t sequence=0;uint8_t status=Ok;uint32_t claimed=0;uint32_t counters[CounterCount]={};};
#pragma pack(pop)
static_assert(sizeof(Request)==10 && sizeof(Info)==13+4*CounterCount,"Achievement wire layout");
inline bool Valid(const Request& r){return r.header==CGHeader && r.length==sizeof(r) && r.sequence && (r.action==List || (r.action==Claim && r.index<Count));}
}
