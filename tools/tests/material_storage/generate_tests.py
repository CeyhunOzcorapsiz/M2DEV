"""Run the complete production escrow/receipt implementation with fake game transport."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[3]
source=(root/'m2dev-server-src/src/game/char_material.cpp').read_text(encoding='utf-8')
item_source=(root/'m2dev-server-src/src/game/item_manager.cpp').read_text(encoding='utf-8')
save_body=item_source[item_source.index('void ITEM_MANAGER::SaveSingleItem'):item_source.index('void ITEM_MANAGER::Update()')]
code=r'''
#include <cstdint>
#include <ctime>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unordered_map>
#include <vector>
using BYTE=uint8_t;using WORD=uint16_t;using DWORD=uint32_t;using INT=int32_t;using LONG=int32_t;
#include "common/material_storage_rules.h"
#include "common/player_save_session.h"
#define CHECK(v) do{if(!(v)){fprintf(stderr,"line %d: %s\n",__LINE__,#v);std::abort();}}while(false)
#define sys_log(...) ((void)0)
#define thecore_memcpy std::memcpy

uint32_t now=100000;uint32_t get_dword_time(){return now;}
void randombytes_buf(void* data,size_t size){memset(data,1,size);}
struct Desc {struct{uint32_t id=10;}account;int phase=1;MaterialStorage::Result reply{};unsigned packets=0;
auto& GetAccountTable(){return account;}uint32_t GetHandle(){return 7;}void SetPhase(int p){phase=p;}
void Packet(const void* p,size_t size){CHECK(size==sizeof(reply));memcpy(&reply,p,size);++packets;}};
using LPDESC=Desc*;
struct CHARACTER;
struct Item {uint32_t id=17,count=10,vnum=100;CHARACTER* owner=nullptr;uint16_t cell=0;bool skip=false,exchanging=false;TItemTable proto{};
uint32_t GetID(){return id;}uint32_t GetCount(){return count;}uint32_t GetVnum(){return vnum;}uint32_t GetOriginalVnum(){return vnum;}
auto GetProto(){return &proto;}bool IsExchanging(){return exchanging;}void SetExchanging(bool b){exchanging=b;}
int GetSocket(unsigned){return 0;}int GetAttributeType(unsigned){return 0;}int GetAttributeValue(unsigned){return 0;}
auto GetOwner(){return owner;}uint16_t GetCell(){return cell;}uint8_t GetWindow(){return INVENTORY;}
LONG sockets[ITEM_SOCKET_MAX_NUM]{};TPlayerItemAttribute attributes[ITEM_ATTRIBUTE_MAX_NUM]{};
auto GetSockets(){return sockets;}auto GetAttributes(){return attributes;}uint32_t GetLastOwnerPID(){return 1;}
bool GetSkipSave(){return skip;}const char* GetName(){return "test";}
void SetSkipSave(bool b){skip=b;}void RemoveFromCharacter();bool AddToCharacter(CHARACTER*,TItemPos);
};using LPITEM=Item*;
std::vector<int> events;
struct ITEM_MANAGER {
std::unordered_map<uint32_t,Item*> items;TItemTable proto{};uint32_t next=1000;unsigned saves=0,destroys=0;
static ITEM_MANAGER& instance(){static ITEM_MANAGER m;return m;}
Item* Find(uint32_t id){auto it=items.find(id);return it==items.end()?nullptr:it->second;}
const TItemTable* GetTable(uint32_t){return &proto;}uint32_t GetNewID(){return next++;}
void SaveSingleItem(Item* item);
Item* CreateItem(uint32_t vnum,uint32_t count,uint32_t id,bool){if(items.count(id))return nullptr;auto* p=new Item;p->id=id;p->count=count;p->vnum=vnum;p->proto=proto;items[id]=p;events.push_back(4);return p;}
void Destroy(Item* item){CHECK(item->skip);items.erase(item->id);++destroys;delete item;}
};
#define M2_DESTROY_ITEM(p) ITEM_MANAGER::instance().Destroy(p)
namespace quest{struct PC{bool IsRunning(){return false;}};struct CQuestManager{static CQuestManager& instance(){static CQuestManager q;return q;}PC* GetPCForce(uint32_t){static PC p;return &p;}};}
struct DBDesc {int GetPhase(){return PHASE_DBCLIENT;} MaterialStorage::DBRequest request{};unsigned packets=0;
unsigned destroys=0;TPlayerItem snapshot{};
void DBPacketHeader(uint16_t header,uint32_t handle,size_t size){if(header==GD::ITEM_SAVE){CHECK(handle==7&&size==sizeof(TPlayerItem));++ITEM_MANAGER::instance().saves;events.push_back(1);}else{CHECK(header==GD::ITEM_DESTROY);++destroys;}}
void Packet(const void* p,size_t size){if(size==sizeof(TPlayerItem))memcpy(&snapshot,p,size);}
void DBPacket(uint16_t header,uint32_t handle,const void* p,size_t size){CHECK(header==GD::MATERIAL_STORAGE && handle==7 && size==sizeof(request));memcpy(&request,p,size);++packets;events.push_back(3);}};
DBDesc db;DBDesc* db_clientdesc=&db;
struct CHARACTER {
Desc desc;Item* bag[inventory_layout::Capacity]{};bool dead=false,failAdd=false;unsigned sync=0;
MaterialStorage::DBRequest m_materialRequest{};uint32_t m_materialSequence=0,m_materialStarted=0,m_materialBurstStarted=0,m_materialListSequence=0,m_materialListStarted=0;uint16_t m_materialBurst=0;
Desc* GetDesc(){return &desc;}const char* GetName(){return "test";}bool IsPC(){return true;}bool IsItemLoaded(){return true;}uint32_t GetPlayerID(){return 1;}
bool IsMaterialPending()const{return m_materialRequest.sequence!=0;}
bool IsStoragePending()const{return IsMaterialPending();}
bool IsDead(){return dead;}bool IsStun(){return false;}bool CanHandleItem(){return !IsMaterialPending();}bool CanWarp(){return true;}
bool GetExchange(){return false;}bool IsOpenSafebox(){return false;}bool GetMyShop(){return false;}bool GetShopOwner(){return false;}uint32_t GetLastAttackTime(){return 0;}
Item* GetInventoryItem(uint16_t cell){return cell<inventory_layout::Capacity?bag[cell]:nullptr;}
bool IsEmptyItemGrid(TItemPos pos,int){return pos.cell<inventory_layout::Capacity && !bag[pos.cell] && (!IsMaterialPending() || m_materialRequest.cell!=pos.cell);}
int GetEmptyInventory(int){for(unsigned i=0;i<inventory_layout::Capacity;++i)if(IsEmptyItemGrid(TItemPos(INVENTORY,i),1))return i;return -1;}
void SyncQuickslot(uint8_t,uint16_t,uint16_t){++sync;}
void MaterialRequest(const MaterialStorage::Request&);void MaterialResult(const MaterialStorage::DBResult&);void DestroyMaterialEscrow();
};
void Item::RemoveFromCharacter(){CHECK(skip && owner);owner->bag[cell]=nullptr;owner=nullptr;events.push_back(2);}
bool Item::AddToCharacter(CHARACTER* ch,TItemPos pos){if(ch->failAdd || ch->bag[pos.cell])return false;owner=ch;cell=pos.cell;ch->bag[cell]=this;return true;}
'''
code+=save_body+source[source.index('namespace {'):source.rfind('#endif')]
code+=r'''
MaterialStorage::DBResult Receipt(const MaterialStorage::DBRequest& request,uint8_t status){
 MaterialStorage::DBResult result{};result.player=request.player;auto& d=result.data;d.sequence=request.sequence;d.action=request.action;
 d.status=status;d.cell=request.cell;d.item=request.item;d.vnum=request.vnum;d.amount=request.amount;return result;
}
int main(){
 auto& manager=ITEM_MANAGER::instance();manager.proto.dwVnum=100;manager.proto.bType=ITEM_MATERIAL;manager.proto.bSize=1;manager.proto.dwFlags=ITEM_FLAG_STACKABLE;
 CHECK(MaterialStorage::Eligible(manager.proto));auto denied=manager.proto;denied.dwAntiFlags=ITEM_ANTIFLAG_SAFEBOX;CHECK(!MaterialStorage::Eligible(denied));denied=manager.proto;denied.aLimits[0].bType=1;CHECK(!MaterialStorage::Eligible(denied));
 PlayerSaveSession::Registry sessions;CHECK(!sessions.Bound(1,2,3));CHECK(sessions.Bind(1,2,3,10));CHECK(sessions.Bound(1,2,3)&&sessions.Account(1)==10);CHECK(!sessions.Bound(1,2,4));
 CHARACTER ch;auto* source=new Item;source->owner=&ch;source->cell=5;source->proto=manager.proto;ch.bag[5]=source;manager.items[source->id]=source;
 MaterialStorage::Request request{};request.sequence=1;request.action=MaterialStorage::Deposit;request.cell=5;
 ch.MaterialRequest(request);CHECK(events==std::vector<int>({1,2,3}));CHECK(ch.IsMaterialPending() && !ch.CanHandleItem());
 CHECK(!ch.bag[5] && source->owner==nullptr && source->skip);CHECK(!ch.IsEmptyItemGrid(TItemPos(INVENTORY,5),1));
 manager.SaveSingleItem(source);CHECK(!db.destroys&&manager.saves==1); // delayed-save queue cannot destroy private escrow
 auto saved=db.request;CHECK(saved.account==10&&saved.player==1&&saved.amount==10&&saved.item==17&&saved.vnum==100);
 auto wrong=Receipt(saved,MaterialStorage::Ok);wrong.data.sequence++;ch.MaterialResult(wrong);CHECK(ch.IsMaterialPending());
 ch.MaterialResult(Receipt(saved,MaterialStorage::Denied));CHECK(!ch.IsMaterialPending()&&ch.bag[5]==source&&!source->skip&&!source->exchanging);
 ch.MaterialRequest(request);CHECK(db.packets==1); // same client ID cannot spend again
 request.sequence=2;ch.MaterialRequest(request);saved=db.request;ch.MaterialResult(Receipt(saved,MaterialStorage::Ok));
 CHECK(!ch.IsMaterialPending()&&!ch.bag[5]&&!manager.Find(17)&&ch.sync==1);
 request={};request.sequence=3;request.action=MaterialStorage::Withdraw;request.vnum=100;request.amount=7;
 ch.MaterialRequest(request);saved=db.request;CHECK(ch.IsMaterialPending()&&!manager.Find(saved.item)&&!ch.bag[saved.cell]);
 ch.MaterialResult(Receipt(saved,MaterialStorage::Ok));CHECK(!ch.IsMaterialPending());auto* delivered=ch.bag[saved.cell];CHECK(delivered&&delivered->id==saved.item&&delivered->count==7&&!delivered->skip);
 auto size=manager.items.size();ch.MaterialResult(Receipt(saved,MaterialStorage::Ok));CHECK(manager.items.size()==size); // duplicate receipt grants nothing
 request.sequence=4;ch.MaterialRequest(request);saved=db.request;ch.MaterialResult(Receipt(saved,MaterialStorage::Unknown));CHECK(ch.desc.phase==PHASE_CLOSE&&!manager.Find(saved.item)&&!ch.IsMaterialPending());
 // A disconnected escrow is disposed without any ITEM_DESTROY database request.
 CHARACTER other;source=new Item;source->id=19;source->owner=&other;source->cell=9;source->proto=manager.proto;other.bag[9]=source;manager.items[19]=source;
 request={};request.sequence=1;request.action=MaterialStorage::Deposit;request.cell=9;other.MaterialRequest(request);other.DestroyMaterialEscrow();CHECK(!manager.Find(19)&&!other.IsMaterialPending());
 request={};request.sequence=1;request.cell=UINT16_MAX;request.action=MaterialStorage::Deposit;CHECK(!MaterialStorage::Valid(request));
 request={};request.sequence=1;request.action=MaterialStorage::Withdraw;request.vnum=100;request.amount=201;CHECK(!MaterialStorage::Valid(request));
 puts("Production material escrow, receipt, reservation, replay, disconnect and protocol guards passed");
}
'''
Path(sys.argv[1],'material_game_tests.cpp').write_text(code,encoding='utf-8')
