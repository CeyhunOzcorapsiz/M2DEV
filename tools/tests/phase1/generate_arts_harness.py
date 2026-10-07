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
#define MIN(a,b) ((a)<(b)?(a):(b))
uint32_t clock_ms = 0;
uint32_t get_dword_time() { return clock_ms; }
constexpr int JOB_SURA = 2, AFF_JUMAGAP = 1;
struct CHARACTER {
    uint32_t pid; bool pc = true;
    uint32_t GetPlayerID() const { return pid; }
    bool IsPC() const { return pc; }
    int GetJob() const { return 0; }
    bool IsAffectFlag(int) const { return false; }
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
    void SendHudUpdate(LPCHARACTER) {}
    void ResetShadowMomentum(LPCHARACTER) {}
    void ProcessCyclonePulse(LPCHARACTER) {}
    void ProcessAbyssalNovaPulse(LPCHARACTER) {}
};
void Require(bool ok) { if (!ok) { std::cerr << "Arts player-clock regression failed\n"; std::exit(1); } }
'''
suffix = r'''
int main() {
    CAlternativeArtsManager manager;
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
    std::cout << "actual Arts heartbeat: independent clocks, boundaries, wrap, cap, relog passed\n";
}
'''
methods = '\n'.join(block(source, 'void CAlternativeArtsManager::' + name + '(')
                    for name in ('InitializeCharacter', 'RemoveCharacter', 'AddFlickerCharge', 'OnHeartbeatPulse'))
Path(sys.argv[1]).write_text(prefix + block(header, 'struct TAlternativeArtState') + ';\n' + manager + methods + suffix, encoding='utf-8')
