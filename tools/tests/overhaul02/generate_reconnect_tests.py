"""Exercise actual server restore, admission hold and successful-entry consumption."""
from pathlib import Path
import re
import sys
root=Path(__file__).resolve().parents[3]
source=(root/'m2dev-server-src/src/game/dungeon.cpp').read_text(encoding='utf-8')
def function(signature):
    start=source.index(signature); brace=source.index('{',start)
    masked=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"', lambda m:' '*len(m[0]), source)
    depth=0
    for end in range(brace,len(source)):
        if masked[end]=='{': depth+=1
        if masked[end]=='}':
            depth-=1
            if not depth: return source[start:end+1]
    raise ValueError(signature)
prefix=r'''
#include "game/reconnect_grace.h"
#include <cstdlib>
#include <vector>
#define CHECK(v) do { if (!(v)) std::abort(); } while(false)
int64_t now=100;
int64_t get_global_time() { return now; }
struct dungeon_id_info { uint32_t dungeon_id=0; };
struct Event { dungeon_id_info* info; int seconds; };
using LPEVENT=Event*;
template<class T> T* AllocEventInfo() { return new T; }
void event_cancel(LPEVENT* event) { if (*event) { delete (*event)->info; delete *event; *event=nullptr; } }
void dungeon_dead_event() {}
LPEVENT event_create(void(*)(),dungeon_id_info* info,int seconds) { return new Event{info,seconds}; }
#define PASSES_PER_SEC(v) (v)
struct CDungeon {
    using IdType=uint32_t;
    IdType m_id; std::vector<int> m_set_pkCharacter; LPEVENT deadEvent=nullptr;
    IdType GetId() { return m_id; }
    void HoldForReconnect(int);
};
struct CDungeonManager {
    reconnect_grace::Registry m_reconnect;
    std::map<int32_t,CDungeon*> maps;
    CDungeon* FindByMapIndex(int32_t map) { auto it=maps.find(map); return it==maps.end()?nullptr:it->second; }
    bool RestoreReconnect(uint32_t,uint32_t,int32_t&,int32_t&,int32_t&);
    void FinishReconnect(uint32_t,uint32_t);
    int ReconnectRemaining(CDungeon::IdType) const;
};
'''
functions='\n'.join(function(s) for s in ('void CDungeon::HoldForReconnect(',
    'bool CDungeonManager::RestoreReconnect(', 'void CDungeonManager::FinishReconnect(',
    'int CDungeonManager::ReconnectRemaining('))
tests=r'''
int main() {
    CDungeon dungeon{30}; CDungeonManager manager; manager.maps[40001]=&dungeon;
    manager.m_reconnect.Remember({10,20,30,40001,111,222,0},100);
    int32_t map=1,x=2,y=3;
    now=101;
    CHECK(!manager.RestoreReconnect(11,20,map,x,y)); CHECK(map==1 && !dungeon.deadEvent);
    CHECK(manager.RestoreReconnect(10,20,map,x,y));
    CHECK(map==40001 && x==111 && y==222 && dungeon.deadEvent->seconds==89);
    CHECK(manager.m_reconnect.Find(10,20,now)); // failed loading retains original admission
    now=160;
    CHECK(manager.RestoreReconnect(10,20,map,x,y));
    CHECK(dungeon.deadEvent->seconds==45);
    CHECK(manager.m_reconnect.Find(10,20,now)->expires==190); // retry cannot extend admission TTL
    manager.FinishReconnect(11,20); CHECK(manager.m_reconnect.Find(10,20,now));
    manager.FinishReconnect(10,20); CHECK(!manager.RestoreReconnect(10,20,map,x,y));
    manager.m_reconnect.Remember({10,20,30,40001,111,222,0},160);
    dungeon.m_id=31; CHECK(!manager.RestoreReconnect(10,20,map,x,y));
    CHECK(!manager.m_reconnect.Find(10,20,now)); // recycled private map invalidates admission
    dungeon.m_id=30; manager.m_reconnect.Remember({10,20,30,40001,111,222,0},160);
    now=250; CHECK(!manager.RestoreReconnect(10,20,map,x,y));
    now=251; manager.m_reconnect.Remember({10,20,30,40001,111,222,0},251);
    dungeon.m_set_pkCharacter.push_back(1); event_cancel(&dungeon.deadEvent);
    CHECK(manager.RestoreReconnect(10,20,map,x,y)); CHECK(!dungeon.deadEvent);
    // Existing live membership is never given a destruction event by reconnect.
}
'''
(Path(sys.argv[1])/'reconnect_server_tests.cpp').write_text(prefix+functions+tests,encoding='utf-8')
