#pragma once
#include "common/rune_table.h"
#include <array>
#include <cstddef>
#include <cstring>
// Rün Çemberi (K29): pure, unit-tested rules. The game side feeds triggers and server time and
// executes the returned fires; nothing here trusts the client or touches characters.
namespace Rune {

inline const Def* Find(uint16_t id){
    for(const auto& d:Defs)if(d.id==id)return &d;
    return nullptr;
}
constexpr uint32_t VnumOf(uint16_t id){return VnumBase+id;}
inline const Def* FromVnum(uint32_t vnum){return vnum>=VnumBase && vnum<=VnumLast?Find(uint16_t(vnum-VnumBase)):nullptr;}

// Awakening (K29): a rune levels while it fires; MaxLevel opens its fixed second mechanic.
constexpr uint32_t LevelXp[MaxLevel+1]={0,0,20,60,140,300}; // xp needed to reach level i
constexpr uint32_t MaxXp=LevelXp[MaxLevel];
constexpr uint8_t LevelOf(uint32_t xp){uint8_t l=1;for(uint8_t i=2;i<=MaxLevel;++i)if(xp>=LevelXp[i])l=i;return l;}

struct Slot {
    uint16_t rune=0;     // catalogue id, 0 = empty
    uint32_t xp=0;
    uint8_t counter=0;   // signals collected towards def->count (transient)
    uint32_t readyAt=0;  // internal cooldown end, server ms (transient)
    uint8_t Level()const{return LevelOf(xp);}
};
struct Circle {
    std::array<Slot,SlotCount> slot{};
    bool Empty()const{for(const auto& s:slot)if(s.rune)return false;return true;}
};
constexpr uint8_t Left(uint8_t i){return uint8_t((i+SlotCount-1)%SlotCount);}
constexpr uint8_t Right(uint8_t i){return uint8_t((i+1)%SlotCount);}

enum class Place:uint8_t {Ok,BadSlot,Unknown,SkillRune,Duplicate};
inline Place CanPlace(const Circle& c,uint8_t slot,uint16_t rune){
    if(slot>=SlotCount)return Place::BadSlot;
    const Def* d=Find(rune);
    if(!d)return Place::Unknown;
    if(d->skillRune)return Place::SkillRune;           // skill runes sit on skills, not on the circle
    for(uint8_t i=0;i<SlotCount;++i)if(i!=slot && c.slot[i].rune==rune)return Place::Duplicate;
    return Place::Ok;
}

// One rune firing: the game executes def->effect, plus def->awaken when awakened.
struct Fire {uint8_t slot=0;const Def* def=nullptr;bool awakened=false;uint8_t depth=0;};
struct Fires {
    std::array<Fire,SlotCount> f{};uint8_t n=0;
    bool fired[SlotCount]{};                            // a slot fires at most once per event
    void Add(const Fire& x){if(n<SlotCount)f[n++]=x;}
};

namespace Detail {
inline void FireSlot(Circle& c,uint8_t i,const Def& d,uint8_t depth,uint32_t now,Fires& out);
// A signal only reaches the two neighbours of the slot that emitted it.
inline void Propagate(Circle& c,uint8_t from,Signal s,uint8_t depth,uint32_t now,Fires& out){
    if(s==Signal::None || depth>MaxDepth)return;
    const uint8_t sides[2]={Left(from),Right(from)};
    for(uint8_t k=0;k<2;++k){
        const uint8_t n=sides[k];
        Slot& slot=c.slot[n];
        const Def* d=Find(slot.rune);
        if(!d || d->trigger!=Trigger::Signal || d->need!=s || out.fired[n])continue;
        if(slot.counter<d->count)++slot.counter;        // capped: waiting on cooldown never overflows
        if(slot.counter>=d->count && now>=slot.readyAt){slot.counter=0;FireSlot(c,n,*d,depth,now,out);}
    }
}
inline void FireSlot(Circle& c,uint8_t i,const Def& d,uint8_t depth,uint32_t now,Fires& out){
    Slot& slot=c.slot[i];
    out.fired[i]=true;
    slot.readyAt=now+d.icd;
    if(slot.xp<MaxXp)++slot.xp;
    out.Add(Fire{i,&d,slot.Level()>=MaxLevel,depth});
    if(d.emitWhen==EmitWhen::Always)Propagate(c,i,d.emit,uint8_t(depth+1),now,out);
}
}

// A game event (crit, kill, skill cast, dodge...). Fires every ready rune listening to it and
// the signal chain they start, at most MaxDepth links deep.
inline void Dispatch(Circle& c,Trigger t,uint32_t now,Fires& out){
    if(t==Trigger::None || t==Trigger::Signal)return;
    for(uint8_t i=0;i<SlotCount;++i){
        const Def* d=Find(c.slot[i].rune);
        if(!d || d->skillRune || d->trigger!=t || out.fired[i] || now<c.slot[i].readyAt)continue;
        Detail::FireSlot(c,i,*d,0,now,out);
    }
}
// Conditional emits (EmitWhen::Crit) are decided by the game after it resolved the hit.
inline void Emit(Circle& c,uint8_t from,Signal s,uint8_t depth,uint32_t now,Fires& out){
    if(from<SlotCount)Detail::Propagate(c,from,s,uint8_t(depth+1),now,out);
}

// Persistence: version byte + SlotCount x {u16 rune, u32 xp}, little endian. Counters and
// cooldowns are transient. Decode rejects any length but the exact one and unknown runes.
constexpr uint8_t BlobVersion=1;
constexpr size_t BlobSize=1+SlotCount*6;
inline void Encode(const Circle& c,uint8_t (&out)[BlobSize]){
    out[0]=BlobVersion;
    for(uint8_t i=0;i<SlotCount;++i){
        uint8_t* p=out+1+i*6;const Slot& s=c.slot[i];
        p[0]=uint8_t(s.rune);p[1]=uint8_t(s.rune>>8);
        for(int b=0;b<4;++b)p[2+b]=uint8_t(s.xp>>(8*b));
    }
}
inline bool Decode(const uint8_t* data,size_t len,Circle& c){
    c=Circle{};
    if(!data || len!=BlobSize || data[0]!=BlobVersion)return false;
    Circle t;
    for(uint8_t i=0;i<SlotCount;++i){
        const uint8_t* p=data+1+i*6;
        const uint16_t rune=uint16_t(p[0]|p[1]<<8);
        uint32_t xp=0;for(int b=0;b<4;++b)xp|=uint32_t(p[2+b])<<(8*b);
        if(rune && CanPlace(t,i,rune)!=Place::Ok)return false;
        t.slot[i].rune=rune;t.slot[i].xp=xp>MaxXp?MaxXp:xp;
    }
    c=t;
    return true;
}
}
