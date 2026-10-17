"""Execute production combat tracker with a deterministic clock and fake world."""
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[2]
src = root / "m2dev-client-src/src/UserInterface"
def without_includes(name):
    return re.sub(r"^#(?:include|pragma).*\n", "", (src / name).read_text(encoding="utf-8"), flags=re.M)
prefix = r'''
#include <cstdint>
#include <string>
#include <vector>
#include <deque>
#include <algorithm>
#include <cassert>
#include <cstdio>
using DWORD=uint32_t;using BYTE=uint8_t;
template<class T> class CSingleton {};
DWORD now=10000;
class CTimer { public: static CTimer& Instance(){static CTimer t;return t;}
 DWORD GetCurrentMillisecond(){return now;} };
class CInstanceBase { public: enum {DAMAGE_CRITICAL=2,DAMAGE_PENETRATE=4};
 const char* GetNameString(){return "Test";} };
class CPythonCharacterManager { public: static CPythonCharacterManager& Instance(){static CPythonCharacterManager c;return c;}
 CInstanceBase* GetInstancePtr(DWORD){return nullptr;} };
'''
tests = r'''
int main(){
 CPythonCombatTracker tracker;
 tracker.OnDealDamage(1,3000000000u,0);
 tracker.OnDealDamage(1,3000000000u,2);
 assert(tracker.GetDPSStats().dwTotalDamage==6000000000ull);
 assert(tracker.GetCurrentDPS()==3000000000ull);
 tracker.SetDPSActive(false);now+=100;tracker.OnDealDamage(1,200,0);
 assert(tracker.GetDPSStats().dwTotalDamage==6000000000ull);
 assert(tracker.GetSecondsSinceLastAction()==0.0f);
 tracker.SetDPSActive(true);tracker.OnDealDamage(1,200,0);
 assert(tracker.GetDPSStats().dwTotalDamage==6000000200ull);
 tracker.OnTakeDamage(0,3000000000u,0);tracker.OnTakeDamage(0,3000000000u,0);
 tracker.OnMainCharacterDead();assert(tracker.GetDeathRecap().dwRecentTotalDamage==6000000000ull);
 assert(tracker.GetDeathRecap().strKillerName=="Bilinmeyen Dusman");
 now+=2001;assert(tracker.GetCurrentDPS()==0);
 puts("PASS: >32-bit totals, rolling DPS, pause, combat clock and unknown attacker");
}
'''
out=root/"build/combat-tracker-review-test";out.mkdir(parents=True,exist_ok=True)
(out/"test.cpp").write_text(prefix+without_includes("PythonCombatTracker.h")+
                           without_includes("PythonCombatTracker.cpp")+tests,encoding="utf-8")
subprocess.run(["cl","/nologo","/EHsc","/utf-8","test.cpp","/Fe:test.exe"],cwd=out,check=True)
subprocess.run([str(out/"test.exe")],cwd=out,check=True)
