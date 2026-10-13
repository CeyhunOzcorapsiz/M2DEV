"""Compile production late-save result and SETUP validation with fake cache/network."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[3]
source=(root/'m2dev-server-src/src/db/ClientManagerMaterial.cpp').read_text(encoding='utf-8')
body=source[source.index('void CClientManager::ResultMaterialSave'):source.rfind('#endif')]
manager=(root/'m2dev-server-src/src/db/ClientManager.cpp').read_text(encoding='utf-8')
destroy=manager[manager.index('void CClientManager::QUERY_ITEM_DESTROY'):manager.index('void CClientManager::QUERY_FLUSH_CACHE')]
a=manager.index('case GD::SETUP:');b=manager.index('case GD::GUILD_CREATE:',a)
prefix=r'''
#include <cstdint>
#include <ctime>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unordered_map>
#include <unordered_set>
#include <memory>
#include <vector>
using BYTE=uint8_t;using WORD=uint16_t;using DWORD=uint32_t;using INT=int32_t;using LONG=int32_t;
#include "common/material_storage_rules.h"
#include "common/account_storage.h"
#include "common/player_save_session.h"
#include "common/item_destroy_guard.h"
#define CHECK(v) do{if(!(v)){fprintf(stderr,"line %d: %s\n",__LINE__,#v);std::abort();}}while(false)
#define sys_err(...) ((void)0)
#define sys_log(...) ((void)0)
bool g_log=false;
const char* GetTablePostfix(){return "";}
constexpr int QID_ITEM_DESTROY=0;
struct CDBManager {unsigned deletes=0;static CDBManager& instance(){static CDBManager db;return db;}void AsyncQuery(const char*){++deletes;}void ReturnQuery(const char*,int,uint32_t,void*){++deletes;}};
struct CItemCache {TPlayerItem item{};auto Get(){return &item;}};
struct CPeer {bool closed=false;uint32_t GetHandle(){return 7;}void Close(){closed=true;}};
struct MaterialQueryContext {uint32_t handle=4;MaterialStorage::DBRequest request{};TPlayerItem save{};};
struct CQueryInfo {void* pvData;};
struct SQLMsg {uint32_t uiSQLErrno=0;void* pvUserData;struct{uint32_t uiAffectedRows=1;}result;auto Get(){return &result;}};
struct CClientManager {
 PlayerSaveSession::Registry m_playerSaveSessions;
 std::unordered_map<uint32_t,unsigned> m_materialSaveOwners,m_materialSaveAccounts,m_materialSaveItems;
 std::unordered_map<uint32_t,TPlayerItem> m_materialPendingSave;
 std::unordered_set<uint32_t> m_materialSaveDestroyed,fenced;
 unsigned puts=0;TPlayerItem cached{};unsigned setups=0;
 bool MaterialItemFenced(uint32_t id){return fenced.count(id)!=0;}
 void PutItemCache(TPlayerItem* p,bool skip){CHECK(skip);cached=*p;++puts;}
 void ResultMaterialSave(CPeer*,SQLMsg*);
 void QUERY_ITEM_DESTROY(CPeer*,const char*);
 CItemCache* GetItemCache(uint32_t){return nullptr;}
 void DeleteItemCache(uint32_t){std::abort();}
 void QUERY_SETUP(CPeer*,uint32_t,const char*){++setups;}
 void Process(CPeer* peer,uint32_t dwLength,const char* data){uint32_t dwHandle=0;switch(GD::SETUP){
'''+manager[a:b]+r'''}}
};
'''
tests=r'''
int main(){
 CClientManager m;CPeer peer;m.m_playerSaveSessions.Bind(1,7,4,10);
 TPlayerItem pending{};pending.id=99;pending.owner=1;pending.window=INVENTORY;
 m.m_materialPendingSave[99]=pending;
 uint32_t packet[2]={99,2};m.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(packet));CHECK(m.m_materialSaveDestroyed.empty()&&!CDBManager::instance().deletes);
 packet[1]=0;m.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(packet));CHECK(m.m_materialSaveDestroyed.empty()&&!CDBManager::instance().deletes);
 packet[1]=1;m.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(packet));CHECK(m.m_materialSaveDestroyed.count(99)&&CDBManager::instance().deletes==1);
 m.m_materialSaveDestroyed.clear();pending.owner=10;pending.window=SAFEBOX;m.m_materialPendingSave[99]=pending;
 packet[1]=10;m.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(packet));CHECK(m.m_materialSaveDestroyed.empty()&&CDBManager::instance().deletes==1);
 packet[1]=1;m.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(packet));CHECK(m.m_materialSaveDestroyed.count(99)&&CDBManager::instance().deletes==2);
 auto result=[&](uint8_t window,uint32_t error=0){
  auto* context=new MaterialQueryContext;context->request.player=1;context->request.account=10;
  context->save.id=99;context->save.owner=window==SAFEBOX?10:1;context->save.window=window;
  context->save.vnum=100;context->save.count=10;
  CQueryInfo info{context};SQLMsg message;message.pvUserData=&info;message.uiSQLErrno=error;
  m.ResultMaterialSave(&peer,&message);
 };
 m.m_materialSaveOwners[1]=2;m.m_materialSaveAccounts[10]=2;m.m_materialSaveItems[99]=2;
 m.m_materialSaveDestroyed.insert(99);
 result(INVENTORY);CHECK(!m.puts && m.m_materialSaveOwners[1]==1);
 result(INVENTORY);CHECK(!m.puts && m.m_materialSaveOwners.empty() && m.m_materialSaveAccounts.empty() && m.m_materialSaveItems.empty() && m.m_materialSaveDestroyed.empty());
 m.m_materialSaveOwners[1]=1;m.m_materialSaveAccounts[10]=1;m.m_materialSaveItems[99]=1;
 result(SAFEBOX);CHECK(!m.puts && m.m_materialSaveOwners.empty()); // AID/PID namespaces never mix
 m.m_materialSaveOwners[1]=1;m.m_materialSaveAccounts[10]=1;m.m_materialSaveItems[99]=1;
 result(INVENTORY);CHECK(m.puts==1 && m.cached.id==99);
 m.m_playerSaveSessions.Bind(1,7,5,10);result(INVENTORY);CHECK(m.puts==1); // stale descriptor cannot populate a new session cache
 result(INVENTORY,1644);CHECK(m.puts==1&&!peer.closed); // retired-ID trigger rejection
 result(INVENTORY,1146);CHECK(peer.closed); // missing schema fails closed
 peer={};TPacketGDSetup setup{};setup.inventoryPages=inventory_layout::PageCount;setup.materialStorage=MaterialStorage::Enabled;setup.accountStorage=AccountStorage::Enabled;
 m.Process(&peer,sizeof(setup),reinterpret_cast<const char*>(&setup));CHECK(!peer.closed && m.setups==1);
 const auto accountCapability=setup.accountStorage;setup.accountStorage=accountCapability?0:1;peer={};
 m.Process(&peer,sizeof(setup),reinterpret_cast<const char*>(&setup));CHECK(peer.closed&&m.setups==1);setup.accountStorage=accountCapability;
 setup.materialStorage=0;peer={};m.Process(&peer,sizeof(setup),reinterpret_cast<const char*>(&setup));CHECK(peer.closed&&m.setups==1);
 setup.materialStorage=1;setup.dwLoginCount=1;TPacketLoginOnSetup login{};login.dwID=10;login.dwPlayerID=1;login.dwDescriptor=4;
 std::vector<char> message(sizeof(setup)+sizeof(login));memcpy(message.data(),&setup,sizeof(setup));memcpy(message.data()+sizeof(setup),&login,sizeof(login));
 peer={};m.Process(&peer,message.size(),message.data());CHECK(!peer.closed&&m.setups==2);
 login.dwDescriptor=0;memcpy(message.data()+sizeof(setup),&login,sizeof(login));peer={};m.Process(&peer,message.size(),message.data());CHECK(peer.closed&&m.setups==2);
 TPlayerItem item{};item.id=99;item.owner=1;item.window=INVENTORY;item.vnum=100;item.count=10;item.alSockets[0]=-1;item.aAttr[0].sValue=-123;
 auto query=MaterialStorage::ItemUpsert(item);CHECK(query.find("4294967295")!=std::string::npos && query.find("-123")!=std::string::npos && query.find("REPLACE")==std::string::npos && query.find("socket3")==std::string::npos);
 puts("Production late-save/destroy/session/retired-ID/SETUP guards and fixed-width SQL passed");
}
'''
Path(sys.argv[1],'material_cache_tests.cpp').write_text(prefix+body+destroy+tests,encoding='utf-8')
