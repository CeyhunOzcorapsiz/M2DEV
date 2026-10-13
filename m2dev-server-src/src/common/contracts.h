#pragma once
#include <cstdint>
// Rota Sözleşmeleri (Revizyon 08, plan §4.6): the player picks a family; the server shows two
// contracts with a clear goal, time limit and reward. There is no blind draw and no reroll:
// offers are a pure function of (character, UTC day, family, slot), so relog or channel change
// shows the same two offers. One active contract at a time; every offer can be taken once a day.
namespace Contract {
#ifdef ENABLE_CONTRACTS
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0390,GCHeader=0x0391;
constexpr uint8_t FamilyCount=6,SlotCount=2,ActiveSlot=0xFF;
enum Family:uint8_t {Hunt=0,Craft,Growth,Loot,Smith,Dungeon};
enum Kind:uint8_t {NoKind=0,KillMobs,KillStones,SealCraft,KillNearLevel,PickMaterials,RefineAttempts,KillBosses};
enum Action:uint8_t {List=1,Accept=2,Claim=3,Abandon=4};
enum Status:uint8_t {Ok=0,Busy,Invalid,HasActive,NoActive,Done,NotFinished,Expired,Full};
constexpr uint32_t DurationSec=3*3600;
constexpr uint32_t DustVnum=59000,DraftBase=205500,InkVnum=205510,SealBase=205000;

struct Offer {uint8_t kind=NoKind;uint16_t target=0;uint32_t rewardVnum=0;uint8_t rewardCount=0;};

constexpr uint32_t Mix(uint32_t x){
    x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;
}
constexpr uint32_t Seed(uint32_t pid,uint32_t day,uint8_t family,uint8_t slot){
    return Mix(pid*0x9E3779B9U ^ Mix(day+0x632BE5ABU) ^ (uint32_t(family)<<8) ^ slot);
}
constexpr uint32_t DayOf(uint32_t unixTime){return unixTime/86400;}
// Target varies 90%..110% of the base, deterministically.
constexpr uint16_t Vary(uint16_t base,uint32_t seed){return uint16_t(base*(90+seed%21)/100);}

// school index for a job/skill group (tools/emblem/generate_seal_items.py layout).
inline Offer MakeOffer(uint32_t pid,uint32_t day,uint8_t family,uint8_t slot,uint8_t job,uint8_t group){
    const uint32_t s=Seed(pid,day,family,slot);
    Offer o;
    const bool hard=slot==1;
    switch(family){
        case Hunt:
            if(hard){o.kind=KillStones;o.target=Vary(8,s);o.rewardVnum=DraftBase+0;o.rewardCount=1;}
            else{o.kind=KillMobs;o.target=Vary(150,s);o.rewardVnum=DustVnum;o.rewardCount=60;}
            break;
        case Craft:
            o.kind=SealCraft;o.target=Vary(hard?6:3,s);if(!o.target)o.target=1;
            o.rewardVnum=hard?InkVnum:DraftBase+1;o.rewardCount=1;
            break;
        case Growth:
            o.kind=KillNearLevel;o.target=Vary(hard?400:200,s);
            o.rewardVnum=hard?DraftBase+2:DustVnum;o.rewardCount=hard?1:80;
            break;
        case Loot:
            o.kind=PickMaterials;o.target=Vary(hard?40:20,s);
            o.rewardVnum=hard?DraftBase+3:DustVnum;o.rewardCount=hard?1:50;
            break;
        case Smith:
            o.kind=RefineAttempts;o.target=Vary(hard?6:3,s);if(!o.target)o.target=1;
            o.rewardVnum=hard?InkVnum:DustVnum;o.rewardCount=hard?1:100;
            break;
        case Dungeon:
        default:
            o.kind=KillBosses;o.target=Vary(hard?4:2,s);if(!o.target)o.target=1;
            if(hard){o.rewardVnum=DraftBase+3;o.rewardCount=2;}
            else if(group>=1 && group<=2 && job<4){
                // A named support seal of the character's own subclass: shown in the offer, never a blind draw.
                const uint32_t school=job*4u+(group-1u)*2u+(s&1u);
                o.rewardVnum=SealBase+school*10u+1u+(s>>1)%5u;o.rewardCount=1;
            }else{o.rewardVnum=DustVnum;o.rewardCount=120;}
            break;
    }
    return o;
}
constexpr uint16_t DoneBit(uint8_t family,uint8_t slot){return uint16_t(1u<<(family*SlotCount+slot));}

#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List,family=0,slot=0;};
struct Info {uint16_t header=GCHeader,length=sizeof(Info);uint32_t sequence=0;uint8_t status=Invalid,family=0,slot=0,kind=0;
             uint16_t target=0,progress=0;uint32_t rewardVnum=0;uint8_t rewardCount=0;uint32_t remainingSec=0;uint8_t done=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==11 && sizeof(Info)==26,"Contract wire layout");
inline bool Valid(const Request& r){
    return r.header==CGHeader && r.length==sizeof(r) && r.sequence && r.action>=List && r.action<=Abandon &&
        (r.action==Claim || r.action==Abandon || (r.family<FamilyCount && r.slot<SlotCount));
}
}
