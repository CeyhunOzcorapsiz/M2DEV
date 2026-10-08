"""Exercise actual attack/PK/war functions and pre-hook Damage authorization."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]

def function(file, signature):
    source = (ROOT / "m2dev-server-src/src/game" / file).read_text(encoding="utf-8")
    start = source.index(signature)
    brace = source.index("{", start)
    end, depth = brace + 1, 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[start:end]

def prefix(file, signature, boundary, tail):
    text = function(file, signature)
    return text[:text.index(boundary)] + tail + "\n}\n"

source = r'''
#include <cstdlib>
#include <cstdint>
#include <iostream>
using DWORD = uint32_t; using BYTE = uint8_t; using EDamageType = int;
enum {PK_MODE_PEACE,PK_MODE_REVENGE,PK_MODE_GUILD,PK_MODE_FREE,PK_MODE_PROTECT,PK_MODE_MAX_NUM};
constexpr int ATTR_BANPK=1,GUILD_WAR_TYPE_MAX_NUM=3,GUILD_WAR_MIN_MEMBER_COUNT=8;
bool test_server=false; int damageHooks=0,duelRequests=0,warRequests=0;
void sys_log(int,const char*,...) {}
struct CGuild {
    bool war=true; int GetID(){return 1;} bool UnderWar(int){return war;}
    int GetLadderPoint(){return 10;} int GetMemberCount(){return 20;}
    bool CanStartWar(BYTE); void RequestDeclareWar(DWORD,BYTE);
};
namespace quest { struct CQuestManager {
    static CQuestManager& instance(){static CQuestManager q;return q;}
    int GetEventFlag(const char*){return 0;}
}; }
struct SECTREE { bool IsAttr(int,int,int){return false;} };
struct CHARACTER;
using LPCHARACTER=CHARACTER*;
struct CHARACTER {
    bool pc=true,dead=false,stun=false; CGuild* guild=nullptr;
    BYTE m_bPKMode=PK_MODE_PEACE; int updates=0;
    bool IsPC(){return pc;} bool IsDead(){return dead;} bool IsStun(){return stun;}
    SECTREE* GetSectree(){return nullptr;} int GetX(){return 0;} int GetY(){return 0;}
    CGuild* GetGuild(){return guild;} int GetMapIndex(){return 1;}
    void UpdatePacket(){++updates;} const char* GetName(){return "test";}
    bool Damage(LPCHARACTER,int,EDamageType); void SetPKMode(BYTE);
};
struct CArenaManager {
    bool allowed=false;
    static CArenaManager& instance(){static CArenaManager a;return a;}
    bool CanAttack(LPCHARACTER,LPCHARACTER){return allowed;}
};
#define IS_CASTLE_MAP(x) false
bool castle_can_attack(LPCHARACTER,LPCHARACTER){return true;}
struct CPVPManager {
    static CPVPManager& instance(){static CPVPManager p;return p;}
    bool CanAttack(LPCHARACTER,LPCHARACTER); void Insert(LPCHARACTER,LPCHARACTER);
};
'''
source += function("battle.cpp", "bool battle_is_attackable(")
source += function("char_battle.cpp", "void CHARACTER::SetPKMode(")
source += function("guild_war.cpp", "bool CGuild::CanStartWar(")
source += prefix("pvp.cpp", "bool CPVPManager::CanAttack(", "\tswitch (pkVictim", "return true;")
source += prefix("pvp.cpp", "void CPVPManager::Insert(", "\tif (pkChr->IsDead()", "++duelRequests;")
source += prefix("guild_war.cpp", "void CGuild::RequestDeclareWar(", "\tif (dwOppGID", "++warRequests;")
source += prefix("char_battle.cpp", "bool CHARACTER::Damage(", "#ifdef ENABLE_ALTERNATIVE_ARTS", "++damageHooks; return true;")
source += r'''
void Require(bool v){if(!v){std::cerr<<"PvE regression failed\n";std::exit(1);}}
int main(){
    CHARACTER a,b,mob; mob.pc=false; CGuild first,second;
#ifdef ENABLE_PVE_ONLY
    constexpr bool playersAllowed=false;
#else
    constexpr bool playersAllowed=true;
#endif
    // Authorize normal, guild and arena attacks through the production function.
    Require(battle_is_attackable(&a,&b)==playersAllowed);
    a.guild=&first;b.guild=&second;
    Require(battle_is_attackable(&a,&b)==playersAllowed);
    a.guild=nullptr;b.guild=nullptr;CArenaManager::instance().allowed=true;
    Require(battle_is_attackable(&a,&b)==playersAllowed);
    CArenaManager::instance().allowed=false;
    Require(battle_is_attackable(&a,&mob) && battle_is_attackable(&mob,&a));
    mob.dead=true;Require(!battle_is_attackable(&a,&mob));mob.dead=false;
    Require(!b.Damage(nullptr,50,0));
    Require(b.Damage(&a,50,0)==playersAllowed);
    Require(damageHooks==(playersAllowed?1:0));
    Require(mob.Damage(&a,50,0) && a.Damage(&mob,50,0));
    Require(a.Damage(&a,50,0)); // Preserve self damage.
    CPVPManager::instance().Insert(&a,&b);first.RequestDeclareWar(2,0);
    Require(duelRequests==(playersAllowed?1:0) && warRequests==(playersAllowed?1:0));
    Require(first.CanStartWar(0)==playersAllowed);
    for(BYTE mode=PK_MODE_PEACE;mode<PK_MODE_MAX_NUM;++mode){
        a.SetPKMode(mode);
        BYTE expected=mode;
        if(!playersAllowed && mode!=PK_MODE_PROTECT)expected=PK_MODE_PEACE;
        else if(mode==PK_MODE_GUILD)expected=PK_MODE_FREE;
        Require(a.m_bPKMode==expected);
    }
    BYTE before=a.m_bPKMode;a.SetPKMode(255);Require(a.m_bPKMode==before);
    mob.SetPKMode(PK_MODE_FREE);Require(mob.m_bPKMode==PK_MODE_FREE);
    std::cout<<"actual PvE attack/guild/arena/PK and pre-hook damage guards passed\n";
}
'''
Path(sys.argv[1]).write_text(source, encoding="utf-8")
