#pragma once
#include "material_storage.h"
// Posta Kutusu: identity-preserving item delivery. Claim reuses the storage
// account lock, journal/nonce replay and session fences of material storage.
namespace Mailbox {
#ifdef ENABLE_MAILBOX
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0340,GCHeader=0x0341,GDHeader=0x90E2,DGHeader=0xA0E2,GDSendHeader=0x90E3;
constexpr uint8_t MaxRows=30;
constexpr uint16_t MaxPending=500; // per character; older mail stays, only listing is bounded
constexpr uint8_t NameBytes=65;
enum Action:uint8_t { List=0, Claim=1 };
enum Kind:uint8_t { System=1, FullInventory=2, ShopReturn=3, Gm=4, BattlePass=5 };
using MaterialStorage::Ok;using MaterialStorage::Busy;using MaterialStorage::Invalid;using MaterialStorage::Denied;
using MaterialStorage::Full;using MaterialStorage::DatabaseError;using MaterialStorage::Unknown;
constexpr uint8_t Missing=MaterialStorage::Insufficient; // mail already claimed or not owned
#pragma pack(push,1)
struct Attribute {uint8_t type=0;int16_t value=0;};
struct Row {uint32_t id=0,vnum=0,amount=0;int32_t sockets[3]{};Attribute attrs[7]{};uint8_t size=0,kind=0;uint32_t created=0;};
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List;uint32_t mail=0,cursor=0;};
struct Data {uint32_t sequence=0;uint8_t action=List,status=Invalid;uint16_t cell=0;uint32_t cursor=0;uint8_t count=0,more=0;Row item{};Row rows[MaxRows]{};};
struct Result {uint16_t header=GCHeader,length=sizeof(Result);Data data{};};
struct DBRequest {uint32_t player=0,account=0,sequence=0;uint8_t action=List;uint16_t cell=0;uint32_t mail=0,vnum=0,amount=0;uint8_t size=0;uint32_t cursor=0;uint8_t nonce[16]{};};
struct DBResult {uint32_t player=0;Data data{};};
// Producer -> db: recipient by PID, or by name when pid==0 (GM tooling).
struct Send {uint32_t player=0;char name[NameBytes]{};uint8_t kind=System;Row item{};};
#pragma pack(pop)
static_assert(sizeof(Attribute)==3 && sizeof(Row)==51,"Mailbox row layout");
static_assert(sizeof(Request)==17 && sizeof(Data)==1595 && sizeof(Result)==1599,"Mailbox client wire layout");
static_assert(sizeof(DBRequest)==48 && sizeof(DBResult)==1599 && sizeof(Send)==121,"Mailbox db wire layout");
inline bool ValidKind(uint8_t kind){return kind>=System && kind<=BattlePass;}
inline bool ValidRow(const Row& r){return r.id && r.vnum && r.amount && r.amount<=200 && r.size>=1 && r.size<=3 && ValidKind(r.kind);}
inline bool Valid(const Request& r){
    if(r.header!=CGHeader || r.length!=sizeof(r) || !r.sequence || r.action>Claim)return false;
    return r.action==List ? !r.mail : (r.mail && !r.cursor);
}
inline bool Valid(const Data& d){
    if(!d.sequence || d.action>Claim || d.status>Unknown || d.count>MaxRows || d.more>1)return false;
    if(d.action==List){
        if(d.cell || d.item.id || (d.more && d.count!=MaxRows) || (!d.count && (d.cursor || d.more)) || (d.count && d.cursor!=d.rows[d.count-1].id))return false;
    }else if(d.count || d.more || d.cursor || d.cell>=inventory_layout::Capacity || (d.status==Ok && !ValidRow(d.item)))return false;
    for(unsigned i=0;i<d.count;++i)if(!ValidRow(d.rows[i]) || (i && d.rows[i-1].id>=d.rows[i].id))return false;
    return true;
}
inline bool Valid(const Send& s){
    if(!ValidKind(s.kind) || !ValidRow(s.item) || !std::memchr(s.name,0,sizeof(s.name)))return false;
    return s.player ? !s.name[0] : s.name[0]!=0;
}
}
