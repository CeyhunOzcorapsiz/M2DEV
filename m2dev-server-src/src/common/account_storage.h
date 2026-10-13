#pragma once
#include "material_storage.h"
namespace AccountStorage {
#ifdef ENABLE_ACCOUNT_STORAGE
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0330,GCHeader=0x0331,GDHeader=0x90E1,DGHeader=0xA0E1;
constexpr uint16_t Capacity=180;
constexpr uint8_t MaxRows=40;
using MaterialStorage::List;using MaterialStorage::Deposit;using MaterialStorage::Withdraw;
using MaterialStorage::Ok;using MaterialStorage::Busy;using MaterialStorage::Invalid;
using MaterialStorage::Denied;using MaterialStorage::Full;using MaterialStorage::DatabaseError;using MaterialStorage::Unknown;
#pragma pack(push,1)
struct Attribute {uint8_t type=0;int16_t value=0;};
struct Row {uint32_t id=0,vnum=0,amount=0;uint16_t slot=0;int32_t sockets[3]{};Attribute attrs[7]{};uint8_t size=0;};
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List;uint16_t cell=0;uint32_t item=0,cursor=0;};
struct Data {uint32_t sequence=0;uint8_t action=List,status=Invalid;uint16_t cell=0;uint32_t cursor=0;uint8_t count=0,more=0;Row item{};Row rows[MaxRows]{};};
struct Result {uint16_t header=GCHeader,length=sizeof(Result);Data data{};};
struct DBRequest {uint32_t player=0,account=0,sequence=0;uint8_t action=List;uint16_t cell=0;uint32_t item=0,vnum=0,amount=0;uint8_t size=0;uint32_t cursor=0;uint8_t nonce[16]{};};
struct DBResult {uint32_t player=0;Data data{};};
#pragma pack(pop)
static_assert(sizeof(Row)==48 && sizeof(Request)==19 && sizeof(DBRequest)==48 && sizeof(Data)==1982 && sizeof(Result)==1986 && sizeof(DBResult)==1986,"Account storage wire layout");
inline bool ValidRow(const Row& r){return r.id && r.vnum && r.amount && r.amount<=200 && r.size>=1 && r.size<=3 && r.slot<Capacity && r.slot/45==(r.slot+(r.size-1)*5)/45;}
inline bool Valid(const Request& r){
    if(r.header!=CGHeader || r.length!=sizeof(r) || !r.sequence || r.action>Withdraw)return false;
    if(r.action==List)return !r.cell&&!r.item;
    return !r.cursor && (r.action==Deposit?r.cell<inventory_layout::Capacity&&!r.item:!r.cell&&r.item);
}
inline bool Valid(const Data& d){
    if(!d.sequence || d.action>Withdraw || d.status>Unknown || d.count>MaxRows || d.more>1)return false;
    if(d.action==List){if(d.cell || d.item.id || (d.more&&d.count!=MaxRows) || (!d.count&&(d.cursor||d.more)) || (d.count&&d.cursor!=d.rows[d.count-1].id))return false;}
    else if(d.count || d.more || d.cursor || d.cell>=inventory_layout::Capacity || (d.status==Ok&&!ValidRow(d.item)))return false;
    for(unsigned i=0;i<d.count;++i)if(!ValidRow(d.rows[i]) || (i&&d.rows[i-1].id>=d.rows[i].id))return false;
    return true;
}
}
