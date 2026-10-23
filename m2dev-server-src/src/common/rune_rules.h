#pragma once
#include "rune_table.h"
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

// Drops (K29, published like K27): runes are dungeon and boss content. Chances in 1/10000.
// difficulty: 0 = open world, 1 Normal, 2 Usta, 3 Efsane (common/dungeon_flow.h); rank: MOB_RANK_*.
struct DropChance {uint16_t circle=0,skill=0;};
constexpr DropChance Drops(uint8_t difficulty,uint8_t rank,bool stone){
    if(stone)return {};
    const bool boss=rank>=4,king=rank>=5;
    if(!difficulty)return boss?DropChance{uint16_t(king?1000:500),0}:DropChance{};
    if(!boss)return {100,0};                                       // any monster inside a dungeon: 1%
    const DropChance table[4]={{0,0},{2000,0},{2000,1500},{3000,2500}};
    const DropChance d=table[difficulty>3?3:difficulty];
    return king?DropChance{uint16_t(d.circle*2>10000?10000:d.circle*2),uint16_t(d.skill*2>10000?10000:d.skill*2)}:d;
}
// The n-th circle (or skill) rune of the catalogue, n taken modulo their count.
inline uint16_t PickRune(bool skill,uint32_t n){
    uint16_t count=0;
    for(const auto& d:Defs)count+=d.skillRune==skill;
    if(!count)return 0;
    uint16_t want=uint16_t(n%count);
    for(const auto& d:Defs)if(d.skillRune==skill && !want--)return d.id;
    return 0;
}

// Rün Tozu (K29): a rune the killer already owns drops as dust instead; dust is spent only in the
// workshop, to design a chosen rune or to feed awakening xp. Index 0 = circle rune, 1 = skill rune.
constexpr uint32_t DustVnum=VnumBase+900;
constexpr uint16_t DustPerDuplicate[2]={5,8};
constexpr uint16_t DesignCost[2]={30,50};
constexpr uint32_t XpPerDust=4;
static_assert(DustVnum<=VnumLast,"Rune dust stays in the rune vnum range");
// Dust actually spent to feed a rune at xp: never more than offered, never past MaxXp.
constexpr uint32_t FeedDust(uint32_t xp,uint32_t offered){
    if(xp>=MaxXp)return 0;
    const uint32_t need=(MaxXp-xp+XpPerDust-1)/XpPerDust;
    return offered<need?offered:need;
}
constexpr uint32_t FedXp(uint32_t xp,uint32_t dust){
    const uint64_t next=uint64_t(xp)+uint64_t(dust)*XpPerDust;
    return next>MaxXp?MaxXp:uint32_t(next);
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
