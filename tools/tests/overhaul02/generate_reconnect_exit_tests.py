"""Run production transfer/exit paths and reconnect admission against fake transport/maps.

This is not a live quest/reward or socket integration test.
"""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[3]
game = root / 'm2dev-server-src/src/game'

def scope(text, signature):
    start = text.index(signature)
    brace = text.index('{', start)
    masked = re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"',
                    lambda m: ' ' * len(m[0]), text)
    depth = 0
    for end in range(brace, len(text)):
        if masked[end] == '{': depth += 1
        if masked[end] == '}':
            depth -= 1
            if depth == 0: return text[start:end + 1]
    raise ValueError(signature)

char = (game / 'char.cpp').read_text(encoding='utf-8')
header = (game / 'char.h').read_text(encoding='utf-8')
desc = (game / 'desc.h').read_text(encoding='utf-8')
dungeon = (game / 'dungeon.cpp').read_text(encoding='utf-8')
command = (game / 'cmd_general.cpp').read_text(encoding='utf-8')
prefix = r'''
#include "game/reconnect_grace.h"
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#define ENABLE_AUTO_RECONNECT
#define CHECK(v) do { if (!(v)) { fprintf(stderr,"line %d: %s\n",__LINE__,#v); std::abort(); } } while(false)
#define sys_log(...) ((void)0)
#define sys_err(...) ((void)0)
#define LC_TEXT(v) (v)
#define PASSES_PER_SEC(v) (v)
enum { PHASE_GAME, PHASE_CLOSE, PHASE_SELECT, PHASE_LOADING, ENTITY_CHARACTER,
       SCMD_LOGOUT, SCMD_QUIT, SCMD_PHASE_SELECT, POINT_HP };
struct PIXEL_POSITION { long x=0,y=0,z=0; };
struct Account { uint32_t id=10; };
struct DESC {
    int phase=PHASE_GAME; bool m_bTransportLoss=false; Account account;
    bool IsPhase(int p) const { return phase==p; }
    void SetPhase(int p) { phase=p; }
    void Packet(const void*,size_t) {}
    void DBPacket(int,int,const void*,size_t) {}
    Account& GetAccountTable() { return account; }
    bool WasTransportLoss() const { return m_bTransportLoss; }
    CLOSE_METHOD
};
DESC db; DESC* db_clientdesc=&db;
struct CDungeon { uint32_t GetId() const { return 30; } long GetMapIndex() const { return 40001; } };
int64_t get_global_time() { return 100; }
struct CHARACTER;
using LPCHARACTER=CHARACTER*; using LPENTITY=CHARACTER*; using LPDESC=DESC*;
struct CDungeonManager {
    reconnect_grace::Registry m_reconnect;
    void RememberReconnect(LPCHARACTER);
};
struct Sectree { void RemoveEntity(CHARACTER*) {} };
struct CHARACTER {
    DESC desc; CDungeon dungeon; bool pc=true; bool m_bReconnectSuppressed=false, showOk=true;
    long map=40001, m_lWarpMapIndex=4, m_lExitMapIndex=4;
    PIXEL_POSITION m_posWarp{111,222,0},m_posExit{111,222,0};
    void* m_pkTimedEvent=nullptr; CDungeonManager* manager=nullptr;
    SUPPRESS_METHOD
    SUPPRESSED_METHOD
    bool IsPC() const { return pc; }
    bool IsType(int) const { return true; }
    DESC* GetDesc() { return &desc; }
    CDungeon* GetDungeon() { return &dungeon; }
    uint32_t GetPlayerID() const { return 20; }
    long GetMapIndex() const { return map; }
    long GetX() const { return 100; } long GetY() const { return 200; }
    const char* GetName() const { return "test"; }
    int GetEmpire() const { return 1; }
    Sectree* GetSectree() { return nullptr; }
    void ViewCleanup() {} void EncodeRemovePacket(CHARACTER*) {} void Stop() {} void Save() {}
    void ChatPacket(int,const char*,...) {}
    void Disconnect(const char*) { manager->RememberReconnect(this); }
    bool Show(long m,long,long,int) { if (showOk) map=m; return showOk; }
    int GetHP() const { return 0; } void PointChange(int,int) {} void DeathPenalty(int) {}
    bool WarpSet(long,long,long=0);
    void WarpEnd();
    void ExitToSavedLocation();
};
struct CMapLocation {
    bool valid=true;
    static CMapLocation& instance() { static CMapLocation map; return map; }
    bool Get(long,long,int32_t& map,uint32_t& addr,uint16_t& port) {
        map=4; addr=1; port=13000; return valid;
    }
};
struct LogManager {
    static LogManager& instance() { static LogManager log; return log; }
    void CharLog(CHARACTER*,int,const char*,const char*) {}
    void DetailLoginLog(bool,CHARACTER*) {}
};
struct TPacketGCWarp { int header,length; long lX,lY; uint32_t lAddr; uint16_t wPort; };
namespace GC { enum { WARP }; }
namespace GD { enum { VALID_LOGOUT }; }
enum { CHAT_TYPE_COMMAND, CHAT_TYPE_INFO };
struct TPacketNeedLoginLogInfo { uint32_t dwPlayerID; };
struct EventInfo { virtual ~EventInfo()=default; };
struct TimedEventInfo : EventInfo { CHARACTER* ch=nullptr; int left_second=0,subcmd=0; };
struct Event { EventInfo* info; };
#define EVENTFUNC(name) int name(Event* event)
struct SECTREE_MANAGER {
    bool recall=true;
    static SECTREE_MANAGER& instance() { static SECTREE_MANAGER s; return s; }
    bool GetRecallPositionByEmpire(long,int,PIXEL_POSITION& p) { p={123,456,0}; return recall; }
    long GetMapIndex(long,long) { return 4; }
};
bool test_server=false, allowed=true;
bool map_allow_find(int) { return allowed; }
int g_bChannel=1;
namespace GG { enum { LOGIN }; }
struct TPacketGGLogin { int header,length; char szName[64]; uint32_t dwPID; int bEmpire,lMapIndex,bChannel; };
struct P2P_MANAGER {
    static P2P_MANAGER& instance() { static P2P_MANAGER p; return p; }
    void Send(const void*,size_t) {}
};
void strlcpy(char* dst,const char* src,size_t size) { snprintf(dst,size,"%s",src); }
#define EMPIRE_START_X(v) 123
#define EMPIRE_START_Y(v) 456
'''
prefix = prefix.replace('CLOSE_METHOD', scope(desc, 'void CloseForTransportLoss()'))
prefix = prefix.replace('SUPPRESS_METHOD', scope(header, 'void SuppressReconnect()'))
prefix = prefix.replace('SUPPRESSED_METHOD', scope(header, 'bool IsReconnectSuppressed()'))
functions = '\n'.join([
    scope(char, 'bool CHARACTER::WarpSet('),
    scope(char, 'void CHARACTER::WarpEnd()'),
    scope(char, 'void CHARACTER::ExitToSavedLocation()'),
    scope(dungeon, 'void CDungeonManager::RememberReconnect('),
    scope(dungeon, 'struct FWarpToPosition\n') + ';',
    scope(dungeon, 'struct FWarpToPositionForce\n') + ';',
    scope(command, 'EVENTFUNC(timed_event)'),
])
# Execute the ordinary town-resurrection branch exactly as production spells it.
restart_function = scope(command, 'ACMD(do_restart)')
start = restart_function.rindex('sys_log(0, "do_restart: restart town");')
restart = restart_function[start:restart_function.index('break;', start)]
assert 'GetRecallPositionByEmpire' in restart
functions += '\nvoid RestartTown(CHARACTER* ch) {\n' + restart + '\n}\n'
tests = r'''
int main() {
    CDungeonManager manager;
    auto disconnect = [&](CHARACTER& ch) { ch.desc.CloseForTransportLoss(); manager.RememberReconnect(&ch); };
    auto absent = [&]() { CHECK(!manager.m_reconnect.Find(10,20,100)); };
    auto fresh = [&]() { manager.m_reconnect.Consume(20); CHARACTER ch; ch.manager=&manager; return ch; };
    { auto ch=fresh(); disconnect(ch); CHECK(manager.m_reconnect.Find(10,20,100)); }
    // Private-map exit coordinates are populated even when NO warp is in progress.
    { auto ch=fresh(); CHECK(ch.m_posWarp.x); disconnect(ch); CHECK(manager.m_reconnect.Find(10,20,100)); }
    { auto ch=fresh(); CHECK(ch.WarpSet(123,456)); disconnect(ch); absent(); } // town
    { auto ch=fresh(); CHECK(ch.WarpSet(123,456,40001)); ch.WarpEnd();
      CHECK(!ch.IsReconnectSuppressed()); disconnect(ch); CHECK(manager.m_reconnect.Find(10,20,100)); }
    { auto ch=fresh(); CHECK(ch.WarpSet(123,456)); ch.showOk=false; ch.WarpEnd();
      CHECK(ch.IsReconnectSuppressed()); disconnect(ch); absent(); }
    { auto ch=fresh(); CHECK(ch.WarpSet(123,456)); allowed=false; ch.WarpEnd();
      CHECK(ch.IsReconnectSuppressed()); disconnect(ch); absent(); allowed=true; }
    { auto ch=fresh(); ch.ExitToSavedLocation(); disconnect(ch); absent(); }
    { auto ch=fresh(); FWarpToPosition(40002,123,456)(&ch); disconnect(ch); absent(); } // cross-instance floor
    { auto ch=fresh(); FWarpToPositionForce(40001,123,456)(&ch); disconnect(ch); absent(); } // forced floor reload
    { auto ch=fresh(); FWarpToPosition(40001,123,456)(&ch); manager.RememberReconnect(&ch); absent();
      disconnect(ch); CHECK(manager.m_reconnect.Find(10,20,100)); } // same-map Show then real loss
    for (bool recall : {false,true}) { auto ch=fresh(); SECTREE_MANAGER::instance().recall=recall;
      RestartTown(&ch); disconnect(ch); absent(); }
    for (int subcmd : {SCMD_PHASE_SELECT,SCMD_LOGOUT,SCMD_QUIT}) {
      auto ch=fresh(); TimedEventInfo info; info.ch=&ch; info.subcmd=subcmd; Event event{&info};
      CHECK(timed_event(&event)==0); disconnect(ch); absent();
    }
    { auto ch=fresh(); TimedEventInfo info; info.ch=&ch; info.subcmd=SCMD_QUIT; info.left_second=1;
      Event event{&info}; CHECK(timed_event(&event)==1); disconnect(ch);
      CHECK(manager.m_reconnect.Find(10,20,100)); } // countdown not yet committed
    { auto ch=fresh(); ch.desc.SetPhase(PHASE_CLOSE); manager.RememberReconnect(&ch); absent(); } // kick/protocol
    { auto ch=fresh(); ch.desc.phase=PHASE_LOADING; disconnect(ch); absent(); }
    { auto ch=fresh(); manager.m_reconnect.Remember({10,20,30,40001,1,2,0},100);
      ch.desc.phase=PHASE_LOADING; disconnect(ch); CHECK(manager.m_reconnect.Find(10,20,100)->expires==190); }
    { auto ch=fresh(); CMapLocation::instance().valid=false; CHECK(!ch.WarpSet(123,456));
      disconnect(ch); CHECK(manager.m_reconnect.Find(10,20,100)); CMapLocation::instance().valid=true; }
    { auto ch=fresh(); CHECK(!ch.WarpSet(123,456,50001)); disconnect(ch);
      CHECK(manager.m_reconnect.Find(10,20,100)); } // rejected target
    { auto ch=fresh(); manager.m_reconnect.Remember({10,20,30,40001,1,2,0},100);
      ch.WarpSet(123,456); disconnect(ch); absent(); } // old admission explicitly discarded
}
'''
(Path(sys.argv[1]) / 'reconnect_exit_tests.cpp').write_text(prefix + functions + tests, encoding='utf-8')
