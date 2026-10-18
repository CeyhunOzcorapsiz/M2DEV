#pragma once
#include <cstdint>
// D5.1 Gardırop / Görünüm Arşivi: every body armour and weapon a character equips adds its look
// to the account's collection (player.account_appearance, migration 019). A collected look can be
// shown over the equipped item of the same kind; the item itself, its stats and its value do not
// change. Only the appearance other players receive (the character's visible parts) changes.
namespace Wardrobe {
#ifdef ENABLE_WARDROBE
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0D2C,GCHeader=0x0D2D;
constexpr uint16_t MaxLooks=512;
constexpr int64_t ApplyFee=50000;             // Yang sink for each change; clearing is free
enum Slot:uint8_t {Body=0,Weapon=1,SlotCount=2};
enum Action:uint8_t {List=1,Apply=2,Clear=3};
enum Status:uint8_t {Ok=0,Invalid,NotLoaded,NotCollected,NothingEquipped,Incompatible,NoYang,Busy};
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List,slot=Body;uint32_t vnum=0;};
struct Head {uint16_t header=GCHeader,length=sizeof(Head);uint32_t sequence=0;uint8_t action=List,status=Ok;uint32_t looks[SlotCount]{};uint16_t count=0;};  // + uint32 vnums[count]
#pragma pack(pop)
static_assert(sizeof(Request)==14 && sizeof(Head)==20,"Wardrobe wire layout");

// Refine chains (+0..+9) share one look: the collection keeps the chain's +0 vnum.
constexpr uint32_t LookOf(uint32_t vnum){return vnum/10*10;}
inline bool Valid(const Request& r){
    if(r.header!=CGHeader || r.length!=sizeof(r) || !r.sequence || r.slot>=SlotCount)return false;
    switch(r.action){
        case List:return r.vnum==0;
        case Apply:return r.vnum!=0 && LookOf(r.vnum)==r.vnum;
        case Clear:return r.vnum==0;
        default:return false;
    }
}
constexpr bool ValidHead(uint16_t count,uint16_t length,size_t total){
    return count<=MaxLooks && length==total && total==sizeof(Head)+size_t(count)*4u;
}
}
