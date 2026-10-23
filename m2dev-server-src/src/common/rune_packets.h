#pragma once
#include "rune_types.h"
#include <cstdint>
// Rün Çemberi (K29) wire layout. Runes are ITEM_EMBLEM items (SEAL_RUNE / SEAL_SKILL_RUNE) that
// live in the seal vault window and wear in the cells after the 14 seal slots: wear
// WEAR_MAX_NUM + CircleWearOffset + i for the circle, + SkillWearOffset + i for skill runes.
namespace Rune {
#ifdef ENABLE_RUNE_CIRCLE
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint8_t CircleWearOffset=14,SkillWearOffset=CircleWearOffset+SlotCount,WearSlots=SlotCount*2;
constexpr uint16_t CGRequest=0x0420,GCResult=0x0421,GCState=0x0422,GCFx=0x0423;
// Design: cell = catalogue id of the wanted rune. Feed: slot = circle slot, cell = dust offered.
enum ReqAction:uint8_t {PlaceRune=1,RemoveRune=2,DesignRune=3,FeedRune=4};
enum Status:uint8_t {Ok=0,Busy,Invalid,NotRune,WrongKind,Duplicate,Full,NoDust,Awakened};
#pragma pack(push,1)
// slot 0..5 = circle, 6..11 = skill rune of the n-th attack skill of the character's group.
struct Request {uint16_t header=CGRequest,length=sizeof(Request);uint32_t sequence=0;uint8_t action=PlaceRune;uint16_t cell=0;uint8_t slot=0;};
struct Result {uint16_t header=GCResult,length=sizeof(Result);uint32_t sequence=0;uint8_t action=0,status=Invalid,slot=0;};
struct SlotState {uint16_t rune=0;uint8_t level=0,counter=0;uint16_t cooldown=0;};   // cooldown: remaining ms, capped 65535
struct State {uint16_t header=GCState,length=sizeof(State);SlotState slot[WearSlots]{};};
struct Fx {uint16_t header=GCFx,length=sizeof(Fx);uint8_t action=0,slot=0;uint32_t vid=0;int32_t x=0,y=0;uint16_t radius=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==12 && sizeof(Result)==11 && sizeof(SlotState)==6,"Rune wire layout");
static_assert(sizeof(State)==4+WearSlots*6 && sizeof(Fx)==20,"Rune wire layout");
inline bool Valid(const Request& r){return r.header==CGRequest && r.length==sizeof(r) && r.sequence && r.action>=PlaceRune && r.action<=FeedRune && r.slot<WearSlots;}
constexpr bool IsCircleSlot(uint8_t slot){return slot<SlotCount;}
}
