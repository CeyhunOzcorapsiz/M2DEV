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
#include <map>
#include <string>
#include "common/attr_refine.h"
using BYTE=uint8_t; using DWORD=uint32_t; using VID=uint32_t;
#define CHECK(x) do { if(!(x)){std::fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);std::exit(1);} } while(false)
#define MINMAX(a,b,c) ((b)<(a)?(a):((b)>(c)?(c):(b)))
constexpr int INVENTORY_MAX_NUM=180,POINT_GOLD=1;
struct ResultSet { unsigned fields=1,rows=1; const char* value="0"; bool missingRow=false; };
using MYSQL_ROW=const char**;
unsigned mysql_num_fields(ResultSet* r){return r->fields;}
unsigned mysql_num_rows(ResultSet* r){return r->rows;}
MYSQL_ROW mysql_fetch_row(ResultSet* r){return r->missingRow?nullptr:&r->value;}
struct SQLResult { ResultSet* pSQLResult=nullptr; };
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
struct Desc { DWORD handle=10; unsigned replies=0; AttrRefine::Result last{};
 DWORD GetHandle(){return handle;} void Packet(const void* p,size_t n){CHECK(n==sizeof(last));std::memcpy(&last,p,n);++replies;}
};
struct CHARACTER { Desc desc; bool connected=true; VID vid=20; Item item; int gold=2000000,dust=500;
 uint32_t m_attrRefineSequence=0; bool m_attrRefinePending=false;
 Desc* GetDesc(){return connected?&desc:nullptr;} VID GetVID(){return vid;} DWORD GetPlayerID(){return 1;}
 bool IsPC(){return true;} bool IsDead(){return false;} bool CanHandleItem(){return true;}
 bool GetExchange(){return false;} bool IsOpenSafebox(){return false;} bool GetMyShop(){return false;} bool GetShopOwner(){return false;}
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
struct DBManager { std::function<void(SQLMsg*)> callback; unsigned writes=0;
 static DBManager& instance(){static DBManager d;return d;}
 template<class F,class... A> void FuncQuery(F f,const char*,A...){callback=f;}
 template<class... A> void Query(const char*,A...){++writes;}
};
struct LogManager {static LogManager& instance(){static LogManager l;return l;}
 void ItemLog(CHARACTER*,Item*,const char*,const char*){}
};
'''
tests = r'''
void Start(CHARACTER& ch,uint8_t action=AttrRefine::Refine){
 CHARACTER_MANAGER::instance().current=&ch; DBManager::instance().writes=0;
 AttrRefine::Request r; r.sequence=++ch.m_attrRefineSequence; --ch.m_attrRefineSequence;r.action=action;
 ch.AttrRefineRequest(r);CHECK(ch.m_attrRefinePending);
}
void Unchanged(const CHARACTER& ch){CHECK(ch.gold==2000000&&ch.dust==500&&ch.item.value==5);CHECK(!DBManager::instance().writes);}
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
  DBManager::instance().callback(input);Unchanged(ch);CHECK(!ch.m_attrRefinePending);
  CHECK(ch.desc.last.status==DatabaseError&&ch.desc.replies==1);result.pSQLResult=&rows;
 }
 // A clean empty SELECT and a valid existing row remain usable for preview/refine.
 for(bool empty:{false,true}){
  CHARACTER ch;Start(ch,Preview);rows={};rows.rows=empty?0:1;rows.value="3";msg={0,&result};
  DBManager::instance().callback(&msg);Unchanged(ch);CHECK(ch.desc.last.status==Ok&&ch.desc.last.used==(empty?0:3));
 }
 {CHARACTER ch;Start(ch);rows={};rows.rows=0;DBManager::instance().callback(&msg);
  CHECK(ch.desc.last.status==Changed&&ch.gold==1900000&&ch.dust==480&&ch.item.value==10&&DBManager::instance().writes==1);}
 {CHARACTER ch;Start(ch);rows={};rows.value="10";DBManager::instance().callback(&msg);Unchanged(ch);CHECK(ch.desc.last.status==NoBudget);}
 // A callback from an earlier login or character incarnation cannot touch the new actor.
 for(int mode=0;mode<4;++mode){
  CHARACTER old;Start(old);auto callback=DBManager::instance().callback;CHARACTER fresh;fresh.m_attrRefinePending=true;
  CHARACTER_MANAGER::instance().current=&fresh;
  if(mode==0)++fresh.desc.handle;if(mode==1)++fresh.vid;if(mode==2)fresh.connected=false;
  if(mode==3)CHARACTER_MANAGER::instance().current=nullptr;
  callback(&msg);Unchanged(fresh);CHECK(fresh.m_attrRefinePending&&fresh.desc.replies==0);
 }
 {CHARACTER ch;Start(ch);ch.item.id++;rows={};DBManager::instance().callback(&msg);Unchanged(ch);CHECK(ch.desc.last.status==Invalid);}
 std::puts("production refine callback: SQL failures, empty/valid/exhausted budget, stale sessions, changed item passed");
}
'''
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
(out / 'refine_callback_tests.cpp').write_text(prefix + source[source.index('namespace {'):source.rfind('#endif')] + tests, encoding='utf-8')
