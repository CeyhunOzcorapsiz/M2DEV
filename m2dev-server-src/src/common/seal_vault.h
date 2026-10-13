#pragma once
#include <array>
#include <cstdint>
#include <cstring>
// Mühür Kasası (K20, #36): 14 seal slots in the former Dragon Soul deck equip area,
// storage in the DRAGON_SOUL_INVENTORY window. Equip/unequip only through this packet,
// so every change is validated against the whole slot set on the server.
namespace SealVault {
#ifdef ENABLE_SEAL_VAULT
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0360,GCHeader=0x0361;
constexpr uint8_t SlotCount=14;
// slot index -> wear cell = WEAR_MAX_NUM + index
enum Category:uint8_t {School=0,Oath=1,Memory=2,Companion=3};
constexpr Category SlotCategory(uint8_t slot){return slot<6?School:slot<9?Oath:slot<13?Memory:Companion;}
enum Action:uint8_t {Equip=1,Unequip=2};
enum Status:uint8_t {Ok=0,Busy,Invalid,WrongSlot,WrongClass,DuplicateSeal,SecondCore,SecondHeavyOath,SlotLocked,Full};
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=Equip;uint16_t cell=0;uint8_t slot=0;};
struct Result {uint16_t header=GCHeader,length=sizeof(Result);uint32_t sequence=0;uint8_t action=0,status=Invalid,slot=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==12 && sizeof(Result)==11,"Seal vault wire layout");
inline bool Valid(const Request& r){return r.header==CGHeader && r.length==sizeof(r) && r.sequence && (r.action==Equip || r.action==Unequip) && r.slot<SlotCount;}

// Item values (tools/emblem/generate_seal_items.py): school v0=school v1=role(1 core) v2=job v3=group;
// oath v0=index v1=heavy; companion v0=role. Subtype = Category.
struct Seal {uint32_t vnum=0;uint8_t category=0;int32_t v0=0,v1=0,v2=0,v3=0;};
using Slots=std::array<Seal,SlotCount>; // vnum==0 -> empty
// Validates the complete set after a candidate change. job/group are the character's.
inline Status Check(const Slots& slots,uint8_t job,uint8_t group){
    unsigned cores=0,heavy=0;
    for(uint8_t i=0;i<SlotCount;++i){
        const auto& s=slots[i];
        if(!s.vnum)continue;
        if(s.category!=SlotCategory(i))return WrongSlot;
        if(s.category==Memory)return SlotLocked; // K10 memories arrive with their own system
        for(uint8_t j=0;j<i;++j)if(slots[j].vnum==s.vnum)return DuplicateSeal;
        if(s.category==School){
            if(s.v2!=job || s.v3!=group || !group)return WrongClass;
            if(s.v1==1 && ++cores>1)return SecondCore;
        }else if(s.category==Oath){
            if(s.v1==1 && ++heavy>1)return SecondHeavyOath;
        }
    }
    return Ok;
}
// Resonance (K7/K13): count of school seals per school; 3 = small, 6 = mastery.
inline std::array<uint8_t,16> Resonance(const Slots& slots){
    std::array<uint8_t,16> counts{};
    for(const auto& s:slots)if(s.vnum && s.category==School && s.v0>=0 && s.v0<16)++counts[s.v0];
    return counts;
}
}
