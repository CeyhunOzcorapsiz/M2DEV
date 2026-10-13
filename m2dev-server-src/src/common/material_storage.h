#pragma once
#include <cstdint>
#include <cstring>
#include <string>
#include "inventory_layout.h"
namespace MaterialStorage {
#ifdef ENABLE_MATERIAL_STORAGE
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0320,GCHeader=0x0321,GDHeader=0x90E0,DGHeader=0xA0E0;
constexpr uint16_t MaxStack=200, MaxKinds=512;
constexpr uint8_t MaxRows=40;
constexpr uint64_t MaxBalance=UINT32_MAX;
enum Action:uint8_t { List=0, Deposit=1, Withdraw=2 };
enum Status:uint8_t { Ok=0, Busy, Invalid, Denied, Full, Insufficient, DatabaseError, Unknown };
#pragma pack(push,1)
struct Request { uint16_t header=CGHeader,length=sizeof(Request); uint32_t sequence=0;
    uint8_t action=List; uint16_t cell=0; uint32_t vnum=0; uint16_t amount=0; uint32_t cursor=0; };
struct Row { uint32_t vnum=0; uint64_t balance=0; };
struct Data { uint32_t sequence=0; uint8_t action=List,status=Invalid; uint16_t cell=0;
    uint32_t item=0,vnum=0; uint16_t amount=0; uint64_t balance=0; uint32_t cursor=0;
    uint8_t count=0,more=0; Row rows[MaxRows]{}; };
struct Result { uint16_t header=GCHeader,length=sizeof(Result); Data data{}; };
struct DBRequest { uint32_t player=0,account=0,sequence=0; uint8_t action=List;
    uint16_t cell=0; uint32_t item=0,vnum=0; uint16_t amount=0; uint32_t cursor=0; uint8_t nonce[16]{}; };
struct DBResult { uint32_t player=0; Data data{}; };
#pragma pack(pop)
static_assert(sizeof(Request)==21 && sizeof(Row)==12 && sizeof(Data)==512 && sizeof(Result)==516 && sizeof(DBRequest)==45 && sizeof(DBResult)==516,"Material storage wire layout");
inline bool Valid(const Request& p) {
    if(p.header!=CGHeader || p.length!=sizeof(p) || !p.sequence || p.action>Withdraw)return false;
    if(p.action==List)return !p.cell&&!p.vnum&&!p.amount;
    if(p.action==Deposit)return p.cell<inventory_layout::Capacity&&!p.vnum&&!p.amount&&!p.cursor;
    return !p.cell&&p.vnum&&p.amount&&p.amount<=MaxStack&&!p.cursor;
}
inline bool Valid(const Data& d) {
    if(!d.sequence || d.action>Withdraw || d.status>Unknown || d.count>MaxRows || d.more>1 || d.balance>MaxBalance)return false;
    if(d.action==List){
        if(d.item || d.vnum || d.amount || d.cell || d.balance || (d.more && d.count!=MaxRows))return false;
        if((!d.count && (d.cursor || d.more)) || (d.count && d.cursor!=d.rows[d.count-1].vnum))return false;
    } else {
        if(d.count || d.more || d.cursor || d.cell>=inventory_layout::Capacity || d.amount>MaxStack)return false;
        if(d.status==Ok && (!d.item || !d.vnum || !d.amount))return false;
    }
    for(unsigned i=0;i<d.count;++i)if(!d.rows[i].vnum || !d.rows[i].balance || d.rows[i].balance>MaxBalance || (i && d.rows[i-1].vnum>=d.rows[i].vnum))return false;
    return true;
}
inline std::string Hex(const uint8_t* p,unsigned size) {
    constexpr char digits[]="0123456789ABCDEF";std::string result;
    for(unsigned i=0;i<size;++i){result+=digits[p[i]>>4];result+=digits[p[i]&15];}return result;
}
}
