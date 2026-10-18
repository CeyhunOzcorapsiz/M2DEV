#pragma once
#include <cstdint>
// C4.3 Yan meslekler. Fishing was already judged by the server: once a fish bites, the chance to
// land it depends on how many milliseconds pass before the player pulls (FishingTime below,
// one row per fish). Mining gains one precise strike per dig: the server picks a short window
// inside the dig, and a strike inside it raises that dig's ore chance. The client only draws
// what the server sends; every judgement stays on the server.
namespace Gathering {
#ifdef ENABLE_GATHERING
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t GCHeader=0x0D23,CGHeader=0x0D24;
enum Kind:uint8_t {None=0,Fishing=1,Mining=2};
constexpr uint8_t TimeTypes=5,Steps=31;
constexpr uint32_t StepMs=200,FishingWindowMs=6000;
constexpr uint8_t NoFishType=0xFF;            // something bit, but nothing can be landed
constexpr uint32_t StrikeLenMs=700;
constexpr int StrikeBonusPct=15;
// Percent chance to land a fish by pull time step (ms rounded up to 200 ms steps), per fish time type.
constexpr uint8_t FishingTime[TimeTypes][Steps]={
    {  0,  0,  0,  0,  0,  2,  4,  8, 12, 16, 20, 22, 25, 30, 50, 80, 50, 30, 25, 22, 20, 16, 12,  8,  4,  2,  0,  0,  0,  0,  0},
    {  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  4,  8, 12, 16, 20, 22, 25, 30, 50, 80, 50, 30, 25, 22, 20},
    { 20, 22, 25, 30, 50, 80, 50, 30, 25, 22, 20, 16, 12,  8,  4,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0},
    {100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100},
    { 20, 20, 20, 20, 20, 22, 24, 28, 32, 36, 40, 42, 45, 50, 70,100, 70, 50, 45, 42, 40, 36, 32, 28, 24, 22, 20, 20, 20, 20, 20},
};
constexpr uint32_t StepFor(uint32_t ms){const uint32_t s=(ms+99)/StepMs;return s>=Steps?Steps-1:s;}  // as fishing::Compute

#pragma pack(push,1)
struct Hook {
    uint16_t header=GCHeader,length=sizeof(Hook);
    uint8_t kind=None,timeType=NoFishType;
    uint16_t toolLevel=0;
    uint32_t sequence=0;                      // mining: echoed by the strike
    uint32_t windowMs=0,strikeStartMs=0,strikeLenMs=0;
};
struct Strike {uint16_t header=CGHeader,length=sizeof(Strike);uint32_t sequence=0;};
#pragma pack(pop)
static_assert(sizeof(Hook)==24,"Gathering hook wire layout");
static_assert(sizeof(Strike)==8,"Gathering strike wire layout");

constexpr bool ValidHook(const Hook& h){
    if(h.header!=GCHeader || h.length!=sizeof(Hook))return false;
    if(h.kind==Fishing)return h.windowMs==FishingWindowMs && (h.timeType<TimeTypes || h.timeType==NoFishType);
    if(h.kind==Mining)return h.sequence && h.windowMs && h.strikeLenMs && h.strikeStartMs+h.strikeLenMs<=h.windowMs;
    return false;
}
// A strike counts when it lands inside [start, start+len) measured from the dig's start.
constexpr bool InStrike(uint32_t elapsedMs,uint32_t startMs,uint32_t lenMs){
    return elapsedMs>=startMs && elapsedMs<startMs+lenMs;
}
constexpr int MiningChance(int basePct,bool precise){
    const int v=basePct+(precise?StrikeBonusPct:0);
    return v<0?0:v>100?100:v;
}
}
