"""Production server permission handler and frozen-input dispatch, with fake transport."""
from pathlib import Path
import re
import sys
root=Path(__file__).resolve().parents[3]
source=(root/'m2dev-server-src/src/game/input_main.cpp').read_text(encoding='utf-8')
header=(root/'m2dev-server-src/src/game/char.h').read_text(encoding='utf-8')
def scope(text, signature):
    start=text.index(signature); brace=text.index('{',start)
    masked=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"',lambda m:' '*len(m[0]),text)
    depth=0
    for end in range(brace,len(text)):
        if masked[end]=='{': depth+=1
        if masked[end]=='}':
            depth-=1
            if not depth: return text[start:end+1]
    raise ValueError(signature)
prefix=r'''
#include "common/packet_headers.h"
#include <unordered_map>
#include <cstring>
#include <cstdlib>
#include <cstdio>
#define ENABLE_CHANNEL_CHANGE
#define ENABLE_PVE_ONLY
#define CHECK(v) do { if (!(v)) { fprintf(stderr,"line %d: %s\n",__LINE__,#v); std::abort(); } } while(false)
#define sys_err(...) ((void)0)
int64_t now=100;
int64_t get_global_time() { return now; }
uint32_t get_dword_time() { return 100000; }
uint8_t g_bChannel=1;
namespace quest {
struct PC { bool running=false; bool IsRunning() { return running; } };
struct CQuestManager {
 PC pc;
 static CQuestManager& instance() { static CQuestManager q; return q; }
 PC* GetPCForce(uint32_t) { return &pc; }
};
}
struct Character {
bool pc=true,dead=false,stun=false,observer=false,canWarp=true,suppressed=false,canHandle=true;
 bool m_bChannelChangePending=false; int64_t m_nextChannelRequest=0;
 bool exchange=false,safebox=false,myShop=false,shopOwner=false,m_offlineShopEditing=false;
 bool GetExchange() { return exchange; } bool IsOpenSafebox() { return safebox; }
 bool GetMyShop() { return myShop; } bool GetShopOwner() { return shopOwner; }
 bool dungeon=false,party=false; long map=1; void* m_pkTimedEvent=nullptr; uint32_t attack=0,m_channelDamageTime=0; int stops=0;
 bool IsPC() { return pc; } bool IsDead() { return dead; } bool IsStun() { return stun; }
 bool IsObserverMode() { return observer; } bool CanWarp() { return canWarp; }
 bool CanHandleItem() { return canHandle; } uint32_t GetPlayerID() { return 72; }
 long GetMapIndex() { return map; } bool GetDungeon() { return dungeon; } bool GetParty() { return party; }
 uint32_t GetLastAttackTime() { return attack; } const char* GetName() { return "test"; }
 void Stop() { ++stops; } void SuppressReconnect() { suppressed=true; }
 bool Damage(Character* pAttacker,int dam,int type);
 PENDING_METHOD
 BEGIN_METHOD
 RATE_METHOD
 DAMAGE_GET_METHOD
 DAMAGE_SET_METHOD
 EDIT_GET_METHOD
 EDIT_SET_METHOD
};
using LPCHARACTER=Character*;
struct Desc {
 Character* ch; int phase=PHASE_GAME; bool canSchedule=true; int scheduled=0; channel_transfer::Result reply{}; int replies=0;
 LPCHARACTER GetCharacter() { return ch; }
 bool IsPhase(int p) { return phase==p; } void SetPhase(int p) { phase=p; }
 bool DelayedDisconnect(int seconds) { if (!canSchedule) return false; scheduled=seconds; return true; }
 void Packet(const void* data,size_t size) { CHECK(size==sizeof(reply)); memcpy(&reply,data,size); ++replies; }
};
using LPDESC=Desc*;
struct P2P_MANAGER {
 bool online=true;
 static P2P_MANAGER& instance() { static P2P_MANAGER p; return p; }
 bool HasChannel(uint8_t channel) { return online && channel==2; }
};
struct CInputMain {
 using Handler=int(CInputMain::*)(LPDESC,const char*);
 struct Entry { Handler handler; bool blockInObserverMode=false; };
 std::unordered_map<uint16_t,Entry> m_handlers;
 int calls=0;
 int Dummy(LPDESC,const char*) { return ++calls; }
 int HandleChannelTransfer(LPDESC,const char*);
 int HandleShopEditor(LPDESC,const char*);
 int Analyze(LPDESC,uint16_t,const char*);
};
'''
for marker,signature in [('PENDING_METHOD','bool IsChannelChangePending()'),
                         ('BEGIN_METHOD','void BeginChannelChange()'),('RATE_METHOD','bool AllowChannelRequest('),
                         ('DAMAGE_GET_METHOD','uint32_t GetChannelDamageTime()'),
                         ('DAMAGE_SET_METHOD','void NoteChannelDamage('),
                         ('EDIT_GET_METHOD','bool IsOfflineShopEditing()'),
                         ('EDIT_SET_METHOD','void SetOfflineShopEditing(')]:
    prefix=prefix.replace(marker,scope(header,signature))
functions=scope(source,'int CInputMain::HandleChannelTransfer(')+'\n'+scope(source,'int CInputMain::Analyze(')
functions+='\n'+scope(source,'int CInputMain::HandleShopEditor(')
damage_source=(root/'m2dev-server-src/src/game/char_battle.cpp').read_text(encoding='utf-8')
damage_head=damage_source[damage_source.index('bool CHARACTER::Damage('):]
damage_head=damage_head[:damage_head.index('#ifdef ENABLE_ALTERNATIVE_ARTS')]
functions+='\n'+damage_head.replace('CHARACTER::Damage','Character::Damage').replace('EDamageType type','int type')+'return false;\n}\n'
tests=r'''
int main() {
 CInputMain input;
 auto run=[&](Character ch,uint8_t status,bool available=true,bool schedule=true) {
  P2P_MANAGER::instance().online=available;
  Desc d{&ch}; d.canSchedule=schedule;
  channel_transfer::Request p; p.id=17; p.channel=2;
  input.HandleChannelTransfer(&d,reinterpret_cast<const char*>(&p));
  CHECK(d.replies==1 && d.reply.id==17 && d.reply.channel==2 && d.reply.status==status);
  CHECK(ch.suppressed==(status==channel_transfer::Accepted));
  CHECK(ch.IsChannelChangePending()==(status==channel_transfer::Accepted));
  CHECK(d.scheduled==(status==channel_transfer::Accepted?1:0));
  if (status==channel_transfer::Accepted) {
   input.m_handlers[CG::PONG]={&CInputMain::Dummy}; input.m_handlers[CG::CHAT]={&CInputMain::Dummy};
   input.calls=0; input.Analyze(&d,CG::CHAT,""); CHECK(input.calls==0);
   input.Analyze(&d,CG::PONG,""); CHECK(input.calls==1);
  }
  input.HandleChannelTransfer(&d,reinterpret_cast<const char*>(&p)); CHECK(d.replies==1); // request throttle
 };
 run(Character{},channel_transfer::Accepted);
 Character ch; ch.map=10001; run(ch,channel_transfer::PrivateMap);
 ch={}; ch.dungeon=true; run(ch,channel_transfer::PrivateMap);
 ch={}; ch.party=true; run(ch,channel_transfer::Party);
 ch={}; ch.dead=true; run(ch,channel_transfer::Busy);
 ch={}; ch.stun=true; run(ch,channel_transfer::Busy);
 ch={}; ch.observer=true; run(ch,channel_transfer::Busy);
 ch={}; ch.canWarp=false; run(ch,channel_transfer::Busy); // production CanWarp carries trade/refine/storage/cube gates
 ch={}; ch.canHandle=false; run(ch,channel_transfer::Busy); // warp/refine/dragon soul window
 ch={}; ch.exchange=true; run(ch,channel_transfer::Busy);
 ch={}; ch.safebox=true; run(ch,channel_transfer::Busy);
 ch={}; ch.myShop=true; run(ch,channel_transfer::Busy);
 ch={}; ch.shopOwner=true; run(ch,channel_transfer::Busy);
 ch={}; ch.SetOfflineShopEditing(true); run(ch,channel_transfer::Busy);
 quest::CQuestManager::instance().pc.running=true; run(Character{},channel_transfer::Busy);
 quest::CQuestManager::instance().pc.running=false;
 ch={}; ch.m_pkTimedEvent=&ch; run(ch,channel_transfer::Busy);
 ch={}; ch.attack=99001; run(ch,channel_transfer::Combat);
 ch={}; ch.attack=90000; run(ch,channel_transfer::Accepted); // exact ten-second boundary
 ch={}; ch.NoteChannelDamage(99001); run(ch,channel_transfer::Combat); // passive player attacked by a monster
 ch={}; ch.NoteChannelDamage(90000); run(ch,channel_transfer::Accepted);
 ch={}; Character mob; mob.pc=false; ch.Damage(&mob,1,0);
 CHECK(ch.GetChannelDamageTime()==get_dword_time()); run(ch,channel_transfer::Combat);
 ch={}; ch.Damage(&ch,1,0); CHECK(ch.GetChannelDamageTime()==0); // environmental self damage is not a hostile hit
 ch={}; Character otherPlayer; ch.Damage(&otherPlayer,1,0); CHECK(ch.GetChannelDamageTime()==0); // PvE prohibition remains first
 run(Character{},channel_transfer::Offline,false);
 run(Character{},channel_transfer::Busy,true,false); // existing disconnect timer
 ch={}; Desc d{&ch}; channel_transfer::Request p; p.id=1; p.channel=1;
 input.HandleChannelTransfer(&d,reinterpret_cast<const char*>(&p)); CHECK(d.reply.status==channel_transfer::CurrentChannel);
 for (int bad : {0,1,2}) {
  ch={}; d=Desc{&ch}; p={}; p.id=1; p.channel=2;
  if (bad==0) p.id=0; if (bad==1) p.channel=33; if (bad==2) p.length=sizeof(p)+1;
  input.HandleChannelTransfer(&d,reinterpret_cast<const char*>(&p)); CHECK(d.phase==PHASE_CLOSE && !d.replies && !ch.suppressed);
 }
 ch={}; d=Desc{&ch}; channel_transfer::Editor editor; editor.active=1;
 input.HandleShopEditor(&d,reinterpret_cast<const char*>(&editor)); CHECK(ch.IsOfflineShopEditing());
 editor.active=0; input.HandleShopEditor(&d,reinterpret_cast<const char*>(&editor)); CHECK(!ch.IsOfflineShopEditing());
 ch.BeginChannelChange(); editor.active=1; input.HandleShopEditor(&d,reinterpret_cast<const char*>(&editor)); CHECK(!ch.IsOfflineShopEditing());
 ch={}; d=Desc{&ch}; editor.active=2; input.HandleShopEditor(&d,reinterpret_cast<const char*>(&editor)); CHECK(d.phase==PHASE_CLOSE);
}
'''
(Path(sys.argv[1])/'channel_server_tests.cpp').write_text(prefix+functions+tests,encoding='utf-8')
