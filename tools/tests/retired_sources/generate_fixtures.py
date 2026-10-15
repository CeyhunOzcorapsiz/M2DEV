"""Compile production method bodies with side-effect doubles and the real Lua VM."""
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[3]
GAME=ROOT/'m2dev-server-src/src/game'
def read(n):return (GAME/n).read_text(encoding='utf-8')
def function(source,signature):
    start=source.index(signature);body=source.index('{',start);depth=1;pos=body+1
    while depth:
        depth+=(source[pos]=='{')-(source[pos]=='}');pos+=1
    return source[start:pos]
manager=read('item_manager.cpp');quest=read('questmanager.cpp');character=read('char_item.cpp')
auto=function(character,'LPITEM CHARACTER::AutoGiveItem(DWORD')
auto=auto[:auto.index('TItemTable * p =')]+ '++sideEffects; return &sentinel; }'
special=function(character,'bool CHARACTER::GiveItemFromSpecialItemGroup(')
special=special[:special.index('std::vector <int> idxes;')]+ '++sideEffects; return true; }'
gate=quest.split('bool CQuestManager::ExecuteQuestScript(PC& pc, const string& quest_name,',1)[1]
gate=gate[gate.index('{')+1:gate.index('QuestState qs =')]
normalize=function(quest,'void CQuestManager::SetEventFlag(')
normalize=normalize[normalize.index('{')+1:normalize.index('int prev_value')]
mount=(ROOT/'m2dev-server/share/locale/english/quest/training_mount.quest').read_bytes().decode('latin1')
snippets=re.findall(r'local remain_time =item.get_socket\(0\).*?pc.remove_item\s*\(5006[78],1\)',mount,re.S)
snippets=[s[s.rfind('local remain_time =item.get_socket(0)',0,s.index('local new_vnum')):] for s in snippets]
assert len(snippets)==2 and all('pc.is_retired_item(new_vnum)' in s for s in snippets)
harness=r'''
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <map>
#include <string>
#include <vector>
#include "POLICY"
#include "QUEST_POLICY"
extern "C" {
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"
}
using namespace std;
using DWORD=uint32_t; using BYTE=uint8_t;
#define itertype(x) decltype((x).begin())
#define IS_SET(value,flag) (((value)&(flag))!=0)
#define CHECK(x) do {if(!(x)){cerr<<"FAIL line "<<__LINE__<<": "<<#x<<"\n";return 1;}}while(0)
template<class... A> void sys_log(A...){}
template<class... A> void sys_err(A...){}
bool test_server=false;
using quest::IsRetiredLegacyQuest;
using quest::IsRetiredBiologistQuest;
struct TPacketSetEventFlag {char szFlagName[64];int lValue;};
namespace GD {constexpr int SET_EVENT_FLAG=1;}
size_t FixtureStrlcpy(char* dst,const char* src,size_t size){if(size){strncpy(dst,src,size-1);dst[size-1]=0;}return strlen(src);}
#define strlcpy FixtureStrlcpy
struct Desc {int writes=0;void DBPacket(int,int,const void*,size_t){++writes;}} descriptor;
auto* db_clientdesc=&descriptor;
struct CQuestManager {
 map<string,int> m_mapEventFlag;
 static CQuestManager& instance(){static CQuestManager q;return q;}
 int GetEventFlag(const string&);bool IsEventFlagSet(const string&);void RequestSetEventFlag(const string&,int);
};
namespace quest {using CQuestManager=::CQuestManager;}
QUEST_GET
QUEST_HAS
QUEST_REQUEST
DROP_PCT
int NormalizeIncoming(const string& name,int value){NORMALIZE return value;}
bool ReachesLua(const string& quest_name){QUEST_GATE return true;}
struct TItemTable {DWORD dwFlags=0,dwGold=10;BYTE bSize=1;char szName[32]="item";};
struct Item {TItemTable proto;DWORD vnum=10,count=1,id=123;
 TItemTable* GetProto(){return &proto;}DWORD GetVnum(){return vnum;}DWORD GetCount(){return count;}DWORD GetID(){return id;}
};
using LPITEM=Item*;Item sentinel;
struct Pos {BYTE window_type=1;uint16_t cell=0;};
struct TShopItemTable {DWORD vnum=0;BYTE count=1;Pos pos;DWORD price=10;BYTE display_pos=0;};
struct SHOP_ITEM {LPITEM pkItem;DWORD itemid,vnum,count,price;};
constexpr int SHOP_HOST_ITEM_MAX_NUM=45,ITEM_FLAG_COUNT_PER_1GOLD=1;
struct Grid {array<bool,45> cells{};void Clear(){cells.fill(false);}int FindBlank(int,int){for(int i=0;i<45;++i)if(!cells[i])return i;return -1;}bool IsEmpty(int p,int,int){return p>=0 && p<45 && !cells[p];}void Put(int p,int,int){cells[p]=true;}};
struct Host {Item item;LPITEM GetItem(Pos){return &item;}const char* GetName(){return "owner";}DWORD GetPlayerID(){return 1;}};
struct FakeSpecial {struct Reward {DWORD vnum;};vector<Reward> m_vecItems;bool IsEmpty()const{return m_vecItems.empty();}};
using CSpecialItemGroup=FakeSpecial;
struct ITEM_MANAGER {
 int allocated=0;TItemTable proto;FakeSpecial* group=nullptr;
 static ITEM_MANAGER& instance(){static ITEM_MANAGER m;return m;}
 LPITEM CreateItem(DWORD,DWORD=1,DWORD=0,bool=false,int=-1){++allocated;return &sentinel;}
 LPITEM CreateDropCandidate(DWORD,DWORD=1,DWORD=0,bool=false,int=-1);
 TItemTable* GetTable(DWORD){return &proto;}
 const FakeSpecial* GetSpecialItemGroup(DWORD){return group;}
};
DROP_FACTORY
struct CShop {Host* m_pkPC=nullptr;Grid grid;Grid* m_pGrid=&grid;vector<SHOP_ITEM> m_itemVector;
 bool IsPCShop(){return m_pkPC!=nullptr;}void SetShopItems(TShopItemTable*,BYTE);
};
SHOP_SET
struct TShopTableEx {DWORD dwVnum=0,dwNPCVnum=0;array<TShopItemTable,45> items;};
struct CShopEx {vector<TShopTableEx> m_vec_shopTabs;bool AddShopTable(TShopTableEx&);};
SHOP_EX
constexpr int CHAT_TYPE_INFO=1;
struct CHARACTER {int sideEffects=0;DWORD GetPlayerID(){return 1;}template<class... A>void ChatPacket(A...){}
 LPITEM AutoGiveItem(DWORD,BYTE=1,int=-1,bool=true);
 bool GiveItemFromSpecialItemGroup(DWORD,vector<DWORD>&,vector<DWORD>&,vector<LPITEM>&,int&);
};
AUTO_PREFIX
SPECIAL_PREFIX
LUA_FUNCTION
int RunLua(const string& snippet,int oldVnum){
 lua_State* L=lua_open();if(!L)return 1;
 luaopen_base(L);
 const char* setup=R"lua(
 gifts=0; costs=0; sockets=0; messages=0
 pc={give_item2_select=function(v,n) gifts=gifts+n end,
     remove_item=function(v,n) costs=costs+n end}
 item={get_vnum=function() return OLD end,get_socket=function() return 100 end,
       set_socket=function(s,v) sockets=sockets+1 end}
 training_mount={extraTime=function(n) return 10 end}
 say=function(s) messages=messages+1 end
 )lua";
 lua_pushnumber(L,oldVnum);lua_setglobal(L,"OLD");
 if(luaL_loadbuffer(L,setup,strlen(setup),"setup")||lua_pcall(L,0,0,0)){lua_close(L);return 2;}
 lua_getglobal(L,"pc");lua_pushstring(L,"is_retired_item");lua_pushcfunction(L,pc_is_retired_item);lua_settable(L,-3);lua_pop(L,1);
 const char* validation="assert(pc.is_retired_item(52061)); assert(not pc.is_retired_item(52006)); assert(pc.is_retired_item(-1)); assert(pc.is_retired_item(4294967296)); assert(pc.is_retired_item('bad')); assert(pc.is_retired_item(0/0)); assert(pc.is_retired_item(1/0)); assert(pc.is_retired_item(1.5));";
 if(luaL_loadbuffer(L,validation,strlen(validation),"helper")||lua_pcall(L,0,0,0)){cerr<<lua_tostring(L,-1)<<endl;lua_close(L);return 3;}
 if(luaL_loadbuffer(L,snippet.data(),snippet.size(),"actual mount upgrade")||lua_pcall(L,0,0,0)){cerr<<lua_tostring(L,-1)<<endl;lua_close(L);return 4;}
 auto value=[&](const char* name){lua_getglobal(L,name);int n=int(lua_tonumber(L,-1));lua_pop(L,1);return n;};
 const bool retired=RetiredContent::ItemVnum(oldVnum+5);
 bool ok=retired?(value("gifts")==0&&value("costs")==0&&value("sockets")==0&&value("messages")==1):
                   (value("gifts")==1&&value("costs")==2&&value("sockets")==1);
 lua_close(L);return ok?0:5;
}
int main(int argc,char** argv){
 if(argc>1 && string(argv[1])=="--dump"){
  for(const auto& r:RetiredContent::Items)for(uint32_t v=r.first;v<=r.last;++v)cout<<"item "<<v<<"\n";
  for(auto n:RetiredContent::EventFlags)cout<<"flag "<<n<<"\n";
  for(auto n:RetiredContent::Quests)cout<<"quest "<<n<<"\n";
  return 0;
 }
 auto& q=CQuestManager::instance();auto& manager=ITEM_MANAGER::instance();CHARACTER ch;
 for(auto name:RetiredContent::EventFlags){
  q.m_mapEventFlag[string(name)]=1000;
  CHECK(q.GetEventFlag(string(name))==0 && !q.IsEventFlagSet(string(name)));
  CHECK(GetDropPerKillPct(100,1000,100,string(name).c_str())==0);
  CHECK(NormalizeIncoming(string(name),1000)==0);
  q.RequestSetEventFlag(string(name),1000);CHECK(descriptor.writes==0);
 }
 q.m_mapEventFlag["horse_skill_book_drop"]=1000;
 CHECK(GetDropPerKillPct(100,1000,100,"horse_skill_book_drop")==4000);
 CHECK(NormalizeIncoming("horse_skill_book_drop",500)==500);
 q.RequestSetEventFlag("horse_skill_book_drop",1000);CHECK(descriptor.writes==1);
 for(auto name:RetiredContent::Quests){
  q.m_mapEventFlag["quest_"+string(name)+"_enabled"]=1;
  CHECK(!ReachesLua(string(name)));
 }
 CHECK(ReachesLua("new_player_guide") && ReachesLua("training_mount"));
 vector<DWORD> v,c;vector<LPITEM> items;int count=0;
 for(const auto& r:RetiredContent::Items)for(uint32_t n=r.first;n<=r.last;++n){
  CHECK(!manager.CreateDropCandidate(n) && manager.allocated==0);
  CHECK(!ch.AutoGiveItem(n) && ch.sideEffects==0);
 }
 CHECK(manager.CreateDropCandidate(59000) && manager.allocated==1);
 CHECK(ch.AutoGiveItem(59000) && ch.sideEffects==1);
 FakeSpecial group;manager.group=&group;
 CHECK(!ch.GiveItemFromSpecialItemGroup(1,v,c,items,count) && ch.sideEffects==1);
 group.m_vecItems={{1},{59000},{71124}};
 CHECK(!ch.GiveItemFromSpecialItemGroup(1,v,c,items,count) && ch.sideEffects==1);
 group.m_vecItems={{1},{59000}};
 CHECK(ch.GiveItemFromSpecialItemGroup(1,v,c,items,count) && ch.sideEffects==2);
 TShopItemTable table[4];table[0].vnum=71124;table[1].vnum=10;table[2].vnum=50160;table[3].vnum=20;
 CShop shop;shop.SetShopItems(table,4);
 CHECK(shop.m_itemVector[0].vnum==10 && shop.m_itemVector[1].vnum==20 && shop.m_itemVector[2].vnum==0);
 Host owner;owner.item.vnum=71124;CShop playerShop;playerShop.m_pkPC=&owner;
 playerShop.SetShopItems(table,1);CHECK(playerShop.m_itemVector[0].vnum==71124);
 TShopTableEx tab;tab.dwVnum=2;tab.items[0].vnum=71124;tab.items[1].vnum=10;
 CShopEx ex;CHECK(ex.AddShopTable(tab));
 CHECK(ex.m_vec_shopTabs[0].items[0].vnum==0 && ex.m_vec_shopTabs[0].items[1].vnum==10 && tab.items[0].vnum==71124);
 const vector<string> mountSnippets{MOUNT_SNIPPETS};
 CHECK(RunLua(mountSnippets[0],52061)==0);CHECK(RunLua(mountSnippets[0],52001)==0);
 CHECK(RunLua(mountSnippets[1],52056)==0);CHECK(RunLua(mountSnippets[1],52011)==0);
 cout<<"Production gates: stale flags, re-enable requests, stale quests, drop/reward, NPC/player shops, mixed/empty groups and real Lua upgrade costs passed\n";
}
'''
replace={
 'POLICY':str((GAME/'retired_content_policy.h').as_posix()),
 'QUEST_POLICY':str((GAME/'retired_quest_policy.h').as_posix()),
 'QUEST_GET':function(quest,'int\tCQuestManager::GetEventFlag('),
 'QUEST_HAS':function(quest,'bool CQuestManager::IsEventFlagSet('),
 'QUEST_REQUEST':function(quest,'void CQuestManager::RequestSetEventFlag('),
 'DROP_PCT':function(manager,'int GetDropPerKillPct('),
 'NORMALIZE':normalize,'QUEST_GATE':gate,
 'DROP_FACTORY':function(manager,'LPITEM ITEM_MANAGER::CreateDropCandidate('),
 'SHOP_SET':function(read('shop.cpp'),'void CShop::SetShopItems('),
 'SHOP_EX':function(read('shopEx.cpp'),'bool CShopEx::AddShopTable('),
 'AUTO_PREFIX':auto,'SPECIAL_PREFIX':special,
 'LUA_FUNCTION':function(read('questlua_pc.cpp'),'int pc_is_retired_item('),
 'MOUNT_SNIPPETS':','.join('R"mount('+s+')mount"' for s in snippets)
}
# One regex pass avoids replacing tokens inside inserted source/header paths.
harness=re.sub(r'\b('+'|'.join(replace)+r')\b',lambda m:replace[m[0]],harness)
Path(sys.argv[1]).write_text(harness,encoding='utf-8')
