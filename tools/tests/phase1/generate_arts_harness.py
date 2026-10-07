"""Exercise actual Arts initialization/heartbeat with independent player clocks."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
source = (ROOT / 'm2dev-server-src/src/game/alternative_arts.cpp').read_text(encoding='utf-8')
header = (ROOT / 'm2dev-server-src/src/game/alternative_arts.h').read_text(encoding='utf-8')

def block(text, marker):
    start = text.index(marker)
    brace = text.index('{', start)
    end, depth = brace + 1, 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]

prefix = r'''
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <unordered_map>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <string>
#define DISTANCE_SQRT(x,y) std::hypot(static_cast<double>(x),static_cast<double>(y))
#define M_PI 3.14159265358979323846
#define MIN(a,b) ((a)<(b)?(a):(b))
uint32_t clock_ms = 0;
uint32_t get_dword_time() { return clock_ms; }
constexpr int JOB_SURA = 2, AFF_JUMAGAP = 1;
constexpr int AFFECT_SHADOW_MOMENTUM=1, POINT_NONE=0, POINT_ATT_GRADE=1;
constexpr int CHAT_TYPE_COMMAND=1, CHAT_TYPE_INFO=2, DAMAGE_TYPE_NORMAL=0;
int number(int,int) { return 100; }
struct SECTREE_MANAGER {
    bool movable=true;
    static SECTREE_MANAGER& instance() { static SECTREE_MANAGER self; return self; }
    bool IsMovablePosition(int,int,int) { return movable; }
};
struct CHARACTER {
    uint32_t pid; bool pc = true;
    int attack=100, x=0, y=0, last_damage=0, removed_affects=0;
    bool show_ok=true;
    std::string hud;
    uint32_t GetPlayerID() const { return pid; }
    bool IsPC() const { return pc; }
    int GetJob() const { return 0; }
    bool IsAffectFlag(int) const { return false; }
    bool IsDead() const { return false; }
    int GetX() const { return x; } int GetY() const { return y; }
    int GetZ() const { return 0; } int GetMapIndex() const { return 1; }
    float GetRotation() const { return 0; }
    uint32_t GetVID() const { return pid; }
    int GetPoint(int) const { return attack; }
    bool Show(int,int px,int py,int) { if(!show_ok)return false; x=px; y=py; return true; }
    void* GetDesc() { return this; }
    template<class... Args> void AddAffect(Args...) {}
    void RemoveAffect(int) { ++removed_affects; }
    void ChatPacket(int type,const char* fmt,...) {
        char buffer[256]; va_list args; va_start(args,fmt);
        vsnprintf(buffer,sizeof(buffer),fmt,args); va_end(args);
        if(type==CHAT_TYPE_COMMAND) hud=buffer;
    }
    void Damage(CHARACTER*,int,int);
};
using LPCHARACTER = CHARACTER*;
'''
manager = r'''
struct CAlternativeArtsManager {
    std::unordered_map<uint32_t, TAlternativeArtState> m_player_states;
    void InitializeCharacter(LPCHARACTER);
    void RemoveCharacter(LPCHARACTER);
    void AddFlickerCharge(LPCHARACTER, uint8_t);
    void OnHeartbeatPulse(LPCHARACTER);
    void SendHudUpdate(LPCHARACTER);
    void ResetShadowMomentum(LPCHARACTER);
    uint8_t GetShadowMomentum(LPCHARACTER);
    void AddShadowMomentum(LPCHARACTER);
    void OnAttackHit(LPCHARACTER,LPCHARACTER,int&);
    bool ConsumeFlickerCharge(LPCHARACTER);
    bool ProcessFlickerStrike(LPCHARACTER,LPCHARACTER);
    bool GetFlickerLanding(LPCHARACTER,LPCHARACTER,int&,int&) const;
    void ProcessCyclonePulse(LPCHARACTER) {}
    void ProcessAbyssalNovaPulse(LPCHARACTER) {}
};
void Require(bool ok) { if (!ok) { std::cerr << "Arts player-clock regression failed\n"; std::exit(1); } }
CAlternativeArtsManager* live_manager = nullptr;
void CHARACTER::Damage(CHARACTER* attacker,int value,int) {
    live_manager->OnAttackHit(attacker,this,value);
    last_damage=value;
}
'''
suffix = r'''
int main() {
    CAlternativeArtsManager manager;
    live_manager=&manager;
    CHARACTER a{1}, b{2}, npc{3, false};
    clock_ms = 100;
    manager.InitializeCharacter(&a);
    clock_ms = 1100;
    manager.InitializeCharacter(&b);
    manager.InitializeCharacter(&npc);
    manager.InitializeCharacter(nullptr);
    Require(manager.m_player_states.size() == 2);
    auto& sa = manager.m_player_states.at(1);
    auto& sb = manager.m_player_states.at(2);
    sa.flicker_charges = sb.flicker_charges = 0;
    clock_ms = 4099;
    manager.OnHeartbeatPulse(&a); manager.OnHeartbeatPulse(&b);
    Require(sa.flicker_charges == 0 && sb.flicker_charges == 0);
    clock_ms = 4100;
    manager.OnHeartbeatPulse(&a); manager.OnHeartbeatPulse(&b);
    Require(sa.flicker_charges == 1 && sb.flicker_charges == 0);
    clock_ms = 5100;
    manager.OnHeartbeatPulse(&b); manager.OnHeartbeatPulse(&a);
    Require(sa.flicker_charges == 1 && sb.flicker_charges == 1);
    clock_ms = 9100;
    manager.OnHeartbeatPulse(&a); manager.OnHeartbeatPulse(&b);
    manager.OnHeartbeatPulse(&a); manager.OnHeartbeatPulse(&b);
    Require(sa.flicker_charges == 2 && sb.flicker_charges == 2);
    clock_ms += 400000;
    manager.OnHeartbeatPulse(&b); manager.OnHeartbeatPulse(&a);
    Require(sa.flicker_charges == 3 && sb.flicker_charges == 3); // no catch-up burst
    sa.flicker_charges = 6;
    clock_ms += 4000; manager.OnHeartbeatPulse(&a);
    Require(sa.flicker_charges == 6);
    sa.flicker_charges = 5;
    ++clock_ms; manager.OnHeartbeatPulse(&a);
    Require(sa.flicker_charges == 5); // no charge bank while full
    manager.RemoveCharacter(&a);
    clock_ms = UINT32_MAX - 2000;
    manager.InitializeCharacter(&a);
    auto& wrapped = manager.m_player_states.at(1);
    wrapped.flicker_charges = 0;
    clock_ms += 3999; manager.OnHeartbeatPulse(&a);
    Require(wrapped.flicker_charges == 0);
    ++clock_ms; manager.OnHeartbeatPulse(&a);
    Require(wrapped.flicker_charges == 1);
    manager.RemoveCharacter(&a);
    manager.OnHeartbeatPulse(&a);
    manager.OnHeartbeatPulse(nullptr);
    Require(manager.m_player_states.size() == 1);
    // Deadline zero is valid when the seven-second effect wraps the clock.
    clock_ms=UINT32_MAX-6999;
    manager.InitializeCharacter(&a);
    Require(a.hud=="art_hud momentum 0 0 6");
    manager.AddShadowMomentum(&a);
    auto& momentum=manager.m_player_states.at(1);
    Require(momentum.shadow_momentum_expire==0);
    Require(manager.GetShadowMomentum(&a)==1);
    manager.SendHudUpdate(&a);
    Require(a.hud=="art_hud momentum 1 7000 6");
    clock_ms=UINT32_MAX;
    Require(manager.GetShadowMomentum(&a)==1);
    clock_ms=0;
    Require(manager.GetShadowMomentum(&a)==0 && a.removed_affects==1);
    Require(momentum.shadow_momentum_stacks==0);
    clock_ms=1000; manager.AddShadowMomentum(&a);
    clock_ms=8000; manager.OnHeartbeatPulse(&a);
    Require(momentum.shadow_momentum_stacks==0 && a.removed_affects==2);
    // Actual Flicker calls the engine's damage hook with unboosted base damage.
    CHARACTER victim{7,false}; victim.x=200;
    clock_ms=10000;
    for(int i=0;i<5;++i) manager.AddShadowMomentum(&a);
    a.attack=100; momentum.flicker_charges=6;
    SECTREE_MANAGER::instance().movable=false;
    Require(!manager.ProcessFlickerStrike(&a,&victim));Require(momentum.flicker_charges==6&&victim.last_damage==0);
    SECTREE_MANAGER::instance().movable=true;a.show_ok=false;
    Require(!manager.ProcessFlickerStrike(&a,&victim));Require(momentum.flicker_charges==6&&victim.last_damage==0);
    a.show_ok=true;
    a.x=INT32_MAX;victim.x=INT32_MIN;
    Require(!manager.ProcessFlickerStrike(&a,&victim));Require(momentum.flicker_charges==6);
    a.x=0;victim.x=200;
    Require(manager.ProcessFlickerStrike(&a,&victim));
    Require(victim.last_damage==495); // 100 * 3 * 1.65, not * 1.65 twice
    a.attack=INT32_MAX;
    Require(manager.ProcessFlickerStrike(&a,&victim));
    Require(victim.last_damage==INT32_MAX);
    momentum.frenzy_charges=255;
    int damage=100;
    manager.OnAttackHit(&a,&victim,damage);
    Require(damage==206); // capped 5 Frenzy stacks after 5 Momentum stacks
    for(uint32_t coefficient : {50u,60u,140u,150u,180u,220u}) {
        Require(arts_rules::ScaleDamage(-1,coefficient)==0);
        Require(arts_rules::ScaleDamage(100,coefficient)==static_cast<int>(coefficient));
        Require(arts_rules::ScaleDamage(INT32_MAX,coefficient)>=0);
    }
    Require(arts_rules::ScaleDamage(INT32_MAX,UINT32_MAX,1)==INT32_MAX);
    Require(arts_rules::ScaleDamage(100,10,0)==0);
    std::cout << "actual Arts heartbeat: independent clocks, boundaries, wrap, cap, relog passed\n";
}
'''
signatures = [("void", n) for n in ('InitializeCharacter', 'RemoveCharacter', 'AddFlickerCharge', 'OnHeartbeatPulse',
                                  'SendHudUpdate', 'ResetShadowMomentum', 'AddShadowMomentum', 'OnAttackHit')]
signatures += [('uint8_t','GetShadowMomentum'),('bool','ConsumeFlickerCharge'),('bool','ProcessFlickerStrike'),('bool','GetFlickerLanding')]
methods = '\n'.join(block(source, kind+' CAlternativeArtsManager::'+name+'(') for kind,name in signatures)
rules=(ROOT/'m2dev-server-src/src/common/arts_rules.h').as_posix()
Path(sys.argv[1]).write_text('#include "'+rules+'"\n'+prefix + block(header, 'struct TAlternativeArtState') + ';\n' + manager + methods + suffix, encoding='utf-8')
