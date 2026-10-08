"""Compile the production PLAYER_SAVE handler with controlled cache/session adapters."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
source = (ROOT / "m2dev-server-src/src/db/ClientManagerPlayer.cpp").read_text(encoding="utf-8")
start = source.index("void CClientManager::QUERY_PLAYER_SAVE(")
brace = source.index("{", start)
end, depth = brace + 1, 1
while depth:
    depth += (source[end] == "{") - (source[end] == "}")
    end += 1
handler = source[start:end]
start = source.index("void CClientManager::RESULT_PLAYER_LOAD(")
brace = source.index("{", start)
end, depth = brace + 1, 1
while depth:
    depth += (source[end] == "{") - (source[end] == "}")
    end += 1
load_handler = source[start:end]
header = (ROOT / "m2dev-server-src/src/common/player_save_session.h").as_posix()
prefix = r'''
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <cstring>
using DWORD = uint32_t;
int g_test_server = 0;
void sys_err(const char*, ...) {}
void sys_log(int,const char*,...) {}
struct TPlayerTable { uint32_t id; int32_t gold; const char* name; int aiPremiumTimes[9]{}; };
namespace DG { enum { PLAYER_LOAD_FAILED=1,PLAYER_LOAD_SUCCESS=2,NEED_LOGIN_LOG=3 }; }
struct TPacketNeedLoginLogInfo { uint32_t dwPlayerID; };
struct CPeer {
    uint32_t handle; std::vector<int> headers;
    uint32_t GetHandle() const { return handle; }
    void EncodeHeader(int header,DWORD,std::size_t) { headers.push_back(header); }
    void Encode(const void*,std::size_t) {}
};
struct CLoginData {
    bool playing = false; uint32_t peer = 22,last = 0; int premium[9]{};
    bool IsPlay() const { return playing; }
    uint32_t GetConnectedPeerHandle() const { return peer; }
    void SetPlay(bool value) { playing = value; }
    int* GetPremiumPtr() { return premium; }
    uint32_t GetLastPlayerID() const { return last; }
    void SetLastPlayerID(uint32_t value) { last = value; }
};
struct MYSQL_RES { TPlayerTable table; bool valid = true; };
bool CreatePlayerTableFromRes(MYSQL_RES* result,TPlayerTable* table) {
    if (!result || !result->valid) return false;
    *table = result->table; return true;
}
#define thecore_memcpy std::memcpy
struct CClientManager {
#ifdef ENABLE_PLAYER_SAVE_SESSION_GUARD
    PlayerSaveSession::Registry m_playerSaveSessions;
#endif
    std::vector<int32_t> savedGold;
    CLoginData* login = nullptr;
    struct ClientHandleInfo { DWORD dwHandle; DWORD account_id; };
    CLoginData* GetLoginDataByAID(DWORD) { return login; }
    void PutPlayerCache(TPlayerTable* table) { savedGold.push_back(table->gold); }
    void QUERY_PLAYER_SAVE(CPeer*, DWORD, TPlayerTable*);
    void RESULT_PLAYER_LOAD(CPeer*,MYSQL_RES*,ClientHandleInfo*);
};
void Require(bool value) { if (!value) { std::cerr << "player save session regression failed\n"; std::exit(1); } }
'''
suffix = r'''
int main() {
    {
        CClientManager loader; CLoginData login; loader.login = &login;
        CPeer oldPeer{11}, currentPeer{22};
        MYSQL_RES result{{7,100,"load"}};
        CClientManager::ClientHandleInfo info{202,1};
        loader.RESULT_PLAYER_LOAD(&oldPeer,&result,&info);
        Require(!login.playing && oldPeer.headers.back() == DG::PLAYER_LOAD_FAILED);
        loader.RESULT_PLAYER_LOAD(&currentPeer,&result,&info);
        Require(login.playing && currentPeer.headers.front() == DG::PLAYER_LOAD_SUCCESS);
        loader.QUERY_PLAYER_SAVE(&currentPeer,202,&result.table);
        Require(loader.savedGold.size() == 1);
        loader.QUERY_PLAYER_SAVE(&oldPeer,202,&result.table);
#ifdef ENABLE_PLAYER_SAVE_SESSION_GUARD
        Require(loader.savedGold.size() == 1);
#else
        Require(loader.savedGold.size() == 2);
#endif
    }
    CClientManager manager; CPeer first{11}, second{22};
    TPlayerTable table{7,100,"test"};
    manager.QUERY_PLAYER_SAVE(&first,101,&table);
    Require(manager.savedGold.size() == 1); // Legacy reconnect/unbound path remains supported.
#ifdef ENABLE_PLAYER_SAVE_SESSION_GUARD
    auto& sessions = manager.m_playerSaveSessions;
    Require(!sessions.Bind(0,11,101) && !sessions.Bind(7,0,101) && !sessions.Bind(7,11,0));
    Require(sessions.Bind(7,11,101));
    manager.QUERY_PLAYER_SAVE(&first,101,&table);
    Require(manager.savedGold.size() == 2);
    table.gold = 999;
    manager.QUERY_PLAYER_SAVE(&first,102,&table); // Relog on same game core.
    manager.QUERY_PLAYER_SAVE(&second,101,&table); // Different core, equal descriptor handle.
    Require(manager.savedGold.size() == 2);
    Require(sessions.Bind(7,22,202));
    manager.QUERY_PLAYER_SAVE(&first,101,&table); // Delayed previous session.
    Require(manager.savedGold.size() == 2);
    sessions.RemovePeer(11); // Removing old peer must not erase newer session.
    manager.QUERY_PLAYER_SAVE(&first,101,&table);
    Require(manager.savedGold.size() == 2);
    table.gold = 90;
    manager.QUERY_PLAYER_SAVE(&second,202,&table);
    Require(manager.savedGold.back() == 90 && manager.savedGold.size() == 3);
    sessions.RemovePeer(22);
    manager.QUERY_PLAYER_SAVE(&second,202,&table); // Existing reconnect behavior, not a V2 strict handshake.
    Require(manager.savedGold.size() == 4);
    Require(sessions.Bind(7,11,303));
    manager.QUERY_PLAYER_SAVE(&second,202,&table);
    Require(manager.savedGold.size() == 4);
    manager.QUERY_PLAYER_SAVE(nullptr,303,&table);
    manager.QUERY_PLAYER_SAVE(&first,303,nullptr);
    Require(manager.savedGold.size() == 4);
#else
    manager.QUERY_PLAYER_SAVE(&second,202,&table);
    Require(manager.savedGold.size() == 2);
#endif
    std::cout << "actual PLAYER_SAVE session/relog/core/reconnect cases passed\n";
}
'''
Path(sys.argv[1]).write_text(f'#include "{header}"\n' + prefix + handler + load_handler + suffix, encoding="utf-8")
