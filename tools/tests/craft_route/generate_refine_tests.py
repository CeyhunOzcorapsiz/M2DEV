"""Compile the production request/callback with controlled DB and game dependencies."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
source = (root / 'm2dev-server-src/src/game/char_attr_refine.cpp').read_text(encoding='utf-8')
prefix = r'''
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <deque>
#include <cstdarg>
#include <map>
#include <string>
#include "common/attr_refine.h"
using BYTE=uint8_t; using DWORD=uint32_t; using VID=uint32_t;
#define CHECK(x) do { if(!(x)){std::fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);std::exit(1);} } while(false)
#define MINMAX(a,b,c) ((b)<(a)?(a):((b)>(c)?(c):(b)))
unsigned errors=0;
#define sys_err(...) (++errors)
constexpr int INVENTORY_MAX_NUM=180,POINT_GOLD=1;
constexpr int PHASE_GAME=1;
struct ResultSet { unsigned fields=1,rows=1; const char* value="0"; bool missingRow=false; };
using MYSQL_ROW=const char**;
unsigned mysql_num_fields(ResultSet* r){return r->fields;}
unsigned mysql_num_rows(ResultSet* r){return r->rows;}
MYSQL_ROW mysql_fetch_row(ResultSet* r){return r->missingRow?nullptr:&r->value;}
struct SQLResult { ResultSet* pSQLResult=nullptr; unsigned uiAffectedRows=0; };
struct SQLMsg { unsigned uiSQLErrno=0; SQLResult* result=nullptr; SQLResult* Get(){return result;} };
struct TItemAttrTable { BYTE bMaxLevelBySet[1]={2}; int lValues[5]={5,10,15,20,25}; };
std::map<BYTE,TItemAttrTable> g_map_itemAttr{{1,{}}};
int number(int,int max){return max;}
struct Item { DWORD id=7; int16_t value=5; bool locked=false;
 int GetAttributeSetIndex(){return 0;} BYTE GetAttributeType(unsigned){return 1;}
 int16_t GetAttributeValue(unsigned){return value;} DWORD GetID(){return id;}
 bool IsExchanging(){return false;} bool isLocked(){return locked;} bool IsEquipped(){return false;}
 void SetForceAttribute(unsigned,BYTE,int16_t n){value=n;}
}; using LPITEM=Item*;
struct Desc { DWORD handle=10; unsigned replies=0; int phase=PHASE_GAME;AttrRefine::Result last{};
 int GetPhase(){return phase;} DWORD GetHandle(){return handle;} void Packet(const void* p,size_t n){CHECK(n==sizeof(last));std::memcpy(&last,p,n);++replies;}
};
struct CHARACTER { Desc desc; bool connected=true; VID vid=20; Item item; int gold=2000000,dust=500;
 uint32_t m_attrRefineSequence=0; bool m_attrRefinePending=false;
 Desc* GetDesc(){return connected?&desc:nullptr;} VID GetVID(){return vid;} DWORD GetPlayerID(){return 1;}
 bool dead=false,stun=false,trading=false; bool IsPC(){return true;} bool IsDead(){return dead;} bool IsStun(){return stun;} bool CanHandleItem(){return true;}
 bool GetExchange(){return trading;} bool IsOpenSafebox(){return false;} bool GetMyShop(){return false;} bool GetShopOwner(){return false;}
 Item* GetInventoryItem(uint16_t cell){return cell==0?&item:nullptr;}
 unsigned CountSpecifyItem(DWORD){return dust;} int GetGold(){return gold;}
 bool RemoveSpecifyItem(DWORD,unsigned n){if(n>unsigned(dust))return false;dust-=n;return true;}
 void PointChange(int,int n,bool){gold+=n;} void AttrRefineRequest(const AttrRefine::Request&);
}; using LPCHARACTER=CHARACTER*;
struct CHARACTER_MANAGER { CHARACTER* current=nullptr;
 static CHARACTER_MANAGER& instance(){static CHARACTER_MANAGER m;return m;}
 CHARACTER* FindByPID(DWORD){return current;}
};
namespace quest { struct PC {bool IsRunning(){return false;}};
struct CQuestManager {static CQuestManager& instance(){static CQuestManager q;return q;} PC* GetPCForce(DWORD){static PC p;return &p;}}; }
struct DBManager { struct Query {std::function<void(SQLMsg*)> callback;std::string sql;};std::deque<Query> pending;
 static DBManager& instance(){static DBManager d;return d;}
 template<class F,class... A> void FuncQuery(F f,const char* format,A...args){char query[512];std::snprintf(query,sizeof(query),format,args...);pending.push_back({f,query});}
 void Run(SQLMsg* msg){CHECK(!pending.empty());auto q=std::move(pending.front());pending.pop_front();q.callback(msg);}
};
struct LogManager {static LogManager& instance(){static LogManager l;return l;}
 void ItemLog(CHARACTER*,Item*,const char*,const char*){}
};
'''
tests = r'''
void Start(CHARACTER& ch,uint8_t action=AttrRefine::Refine){
 CHARACTER_MANAGER::instance().current=&ch; CHECK(DBManager::instance().pending.empty());
 AttrRefine::Request r; r.sequence=ch.m_attrRefineSequence+1;r.action=action;
 ch.AttrRefineRequest(r);CHECK(ch.m_attrRefinePending);
}
void Unchanged(const CHARACTER& ch){CHECK(ch.gold==2000000&&ch.dust==500&&ch.item.value==5);}
int main(){
 using namespace AttrRefine;
 ResultSet rows;SQLResult result{&rows};SQLMsg msg{0,&result};
 // Failures must not be interpreted as a successful SELECT of zero rows.
 for(int mode=0;mode<12;++mode){
  CHARACTER ch;Start(ch);rows={};msg={0,&result};SQLMsg* input=&msg;
  switch(mode){case 0:input=nullptr;break;case 1:msg.uiSQLErrno=2013;break;case 2:msg.result=nullptr;break;
   case 3:result.pSQLResult=nullptr;break;case 4:rows.fields=2;break;case 5:rows.rows=2;break;
   case 6:rows.value=nullptr;break;case 7:rows.value="";break;case 8:rows.value="-1";break;
   case 9:rows.value="11";break;case 10:rows.value="1junk";break;case 11:rows.missingRow=true;break;}
  unsigned beforeErrors=errors;DBManager::instance().Run(input);Unchanged(ch);CHECK(!ch.m_attrRefinePending);
  CHECK(ch.desc.last.status==(mode<4?DatabaseError:CorruptBudget)&&ch.desc.replies==1);CHECK(errors>beforeErrors);result.pSQLResult=&rows;
 }
 // A clean empty SELECT and a valid existing row remain usable for preview/refine.
 for(bool empty:{false,true}){
  CHARACTER ch;Start(ch,Preview);rows={};rows.rows=empty?0:1;rows.value="3";msg={0,&result};
  DBManager::instance().Run(&msg);Unchanged(ch);CHECK(ch.desc.last.status==Ok&&ch.desc.last.used==(empty?0:3));
 }
 auto& db=DBManager::instance();SQLResult writeResult{nullptr,1};SQLMsg written{0,&writeResult};
 // INSERT and CAS UPDATE must both have a confirmed one-row receipt before costs.
 for(bool existing:{false,true})for(int failure=0;failure<5;++failure){
  CHARACTER ch;Start(ch);rows={};rows.rows=existing?1:0;rows.value="3";msg={0,&result};db.Run(&msg);
  CHECK(ch.m_attrRefinePending&&ch.desc.replies==0);Unchanged(ch);
  const auto sql=db.pending.front().sql;
  CHECK(existing?(sql.find("UPDATE") == 0 && sql.find("used=3")!=std::string::npos):sql.find("INSERT") == 0);
  writeResult={nullptr,1};written={0,&writeResult};SQLMsg* receipt=&written;
  if(failure==0)written.uiSQLErrno=1062;if(failure==1)writeResult.uiAffectedRows=0;
  if(failure==2)receipt=nullptr;if(failure==3)written.result=nullptr;if(failure==4)writeResult.uiAffectedRows=2;
  unsigned beforeErrors=errors;db.Run(receipt);Unchanged(ch);CHECK(!ch.m_attrRefinePending&&ch.desc.last.status==DatabaseError);
  CHECK(errors>beforeErrors&&db.pending.empty());
 }
 // Two sequential successes: durable budget 0 -> 1 -> 2 and exactly two costs.
 {CHARACTER ch;unsigned budget=0;for(int attempt=0;attempt<2;++attempt){
   Start(ch);rows={};rows.rows=budget?1:0;std::string value=std::to_string(budget);rows.value=value.c_str();msg={0,&result};db.Run(&msg);
   CHECK(ch.gold==(attempt?1900000:2000000)&&ch.m_attrRefinePending);++budget;
   writeResult={nullptr,1};written={0,&writeResult};db.Run(&written);
   CHECK(!ch.m_attrRefinePending&&ch.desc.last.used==budget);
  }CHECK(budget==2&&ch.gold==1700000&&ch.dust==450&&db.pending.empty());}
 {CHARACTER ch;Start(ch);rows={};rows.value="10";msg={0,&result};db.Run(&msg);Unchanged(ch);CHECK(ch.desc.last.status==NoBudget);}
 // A callback from an earlier login or character incarnation cannot touch the new actor.
 for(int mode=0;mode<4;++mode){
  CHARACTER old;Start(old);CHARACTER fresh;fresh.m_attrRefinePending=true;
  CHARACTER_MANAGER::instance().current=&fresh;
  if(mode==0)++fresh.desc.handle;if(mode==1)++fresh.vid;if(mode==2)fresh.connected=false;
  if(mode==3)CHARACTER_MANAGER::instance().current=nullptr;
  db.Run(&msg);Unchanged(fresh);CHECK(fresh.m_attrRefinePending&&fresh.desc.replies==0&&db.pending.empty());
 }
 {CHARACTER ch;Start(ch);ch.item.id++;rows={};db.Run(&msg);Unchanged(ch);CHECK(ch.desc.last.status==Invalid);}
 // Changes/relog while the write is pending require a confirmed refund, with no costs.
 for(int mode=0;mode<10;++mode){
  CHARACTER ch;Start(ch);rows={};rows.rows=0;msg={0,&result};db.Run(&msg);CHARACTER fresh;
  if(mode==0)ch.item.id++;if(mode==1)ch.item.value++;if(mode==2)ch.item.locked=true;
  if(mode==3)ch.trading=true;if(mode==4)ch.dead=true;
  if(mode==5){fresh.m_attrRefinePending=true;fresh.desc.handle++;CHARACTER_MANAGER::instance().current=&fresh;}
  if(mode==6)ch.connected=false;if(mode==7)ch.dust=0;if(mode==8)ch.gold=0;
  if(mode==9)ch.desc.phase=0;
  const int gold=ch.gold,dust=ch.dust,value=ch.item.value;
  writeResult={nullptr,1};written={0,&writeResult};db.Run(&written);
  CHECK(ch.gold==gold&&ch.dust==dust&&ch.item.value==value);
  CHECK(db.pending.size()==1&&db.pending.front().sql.find("SET used=used-1")!=std::string::npos);
  db.Run(&written);CHECK(db.pending.empty());CHECK(ch.gold==gold&&ch.dust==dust&&ch.item.value==value);
  if(mode==5){Unchanged(fresh);CHECK(fresh.m_attrRefinePending&&fresh.desc.replies==0);}
  else if(mode!=6&&mode!=9)CHECK(!ch.m_attrRefinePending);
 }
 // Refund failures are not silent and never charge; the actor may retry after reconciliation.
 {CHARACTER ch;Start(ch);rows={};rows.rows=0;db.Run(&msg);ch.item.locked=true;writeResult={nullptr,1};db.Run(&written);
  unsigned beforeErrors=errors;writeResult.uiAffectedRows=0;db.Run(&written);Unchanged(ch);
  CHECK(errors>beforeErrors&&ch.desc.last.status==DatabaseError&&!ch.m_attrRefinePending);}
 std::puts("production refine callback: read/write failure, CAS, two successes, reservation-time relog and refund passed");
}
'''
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
(out / 'refine_callback_tests.cpp').write_text(prefix + source[source.index('namespace {'):source.rfind('#endif')] + tests, encoding='utf-8')
