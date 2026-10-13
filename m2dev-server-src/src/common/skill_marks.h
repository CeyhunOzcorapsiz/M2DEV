#pragma once
#include <cstdint>
// Hüner Damgaları (Revizyon 06, K12 + K21): per attack skill, three stages with two
// deterministic options each. No random passive, no roll. Choosing an option consumes one
// Damga Taslağı of the option's family; changing a choice also costs Hüner Mürekkebi and yang,
// and refunds exactly half of the old draft's dust value (K21).
namespace SkillMark {
#ifdef ENABLE_SKILL_MARKS
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0380,GCHeader=0x0381;
constexpr uint8_t Stages=3,Choices=2;
enum Family:uint8_t {Power=0,Rhythm=1,Area=2,Focus=3};
// Options by stage and choice (A=1, B=2). Keep in sync with uiskillmark.py and docs.
enum Option:uint8_t {None=0,Sharp,Thrift,ShortBreath,Multi,BloodPrice,SchoolMark};
constexpr Option Options[Stages][Choices]={{Sharp,Thrift},{ShortBreath,Multi},{BloodPrice,SchoolMark}};
constexpr Family FamilyOf(Option o){
    return o==Sharp||o==BloodPrice?Power:o==Thrift||o==ShortBreath?Rhythm:o==Multi?Area:Focus;
}
// Stage gates until the StarMap mythic nodes exist: skill level 20 (M1), 30 (G1), 40 (P).
constexpr uint8_t StageLevel[Stages]={20,30,40};
// Effects (basis points, 10000 = 100%).
constexpr int32_t SharpDamageBps=800,ThriftSpBps=1500,ShortBreathCooldownBps=1000,BloodDamageBps=1200;
constexpr uint8_t MultiTargets=1;
constexpr int32_t BloodHpFloorPercent=20;
// Items (tools/emblem/generate_seal_items.py).
constexpr uint32_t DraftBase=205500,InkVnum=205510,DustVnum=59000;
constexpr uint32_t DraftVnum(Family f){return DraftBase+f;}
constexpr uint16_t DraftDust=40;               // dust value of one draft; a change refunds half
constexpr uint32_t SelectYang[Stages]={100000,250000,500000};
constexpr uint32_t ChangeYang[Stages]={500000,1000000,2000000};

enum Status:uint8_t {Ok=0,Busy,Invalid,NotAttackSkill,StageLocked,NoDraft,NoInk,NoYang,Same,NotLoaded};
// choices: 2 bits per stage (0 = none, 1 = A, 2 = B).
constexpr uint8_t Get(uint8_t choices,uint8_t stage){return uint8_t((choices>>(stage*2))&3);}
constexpr uint8_t Set(uint8_t choices,uint8_t stage,uint8_t choice){return uint8_t((choices&~(3<<(stage*2)))|((choice&3)<<(stage*2)));}
constexpr bool ValidChoices(uint8_t choices){
    for(uint8_t s=0;s<Stages;++s)if(Get(choices,s)>Choices)return false;
    return (choices>>(Stages*2))==0;
}
inline bool Has(uint8_t choices,Option o){
    for(uint8_t s=0;s<Stages;++s){const uint8_t c=Get(choices,s);if(c && Options[s][c-1]==o)return true;}
    return false;
}
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t skill=0,stage=0,choice=0;};
// Login sync sends one Info per marked skill with sequence 0.
struct Info {uint16_t header=GCHeader,length=sizeof(Info);uint32_t sequence=0;uint8_t status=Invalid,skill=0,choices=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==11 && sizeof(Info)==11,"Skill mark wire layout");
inline bool Valid(const Request& r){return r.header==CGHeader && r.length==sizeof(r) && r.sequence && r.skill && r.stage<Stages && r.choice>=1 && r.choice<=Choices;}
}
