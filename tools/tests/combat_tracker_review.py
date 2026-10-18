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
 tracker.OnMainCharacterDead();assert(tracker.GetDeathRecap().recentHits.empty());
 assert(tracker.GetDeathRecap().dwFatalDamage==0);
 tracker.OnTakeDamage(0,20,0);now+=5001;tracker.OnMainCharacterDead();
 assert(tracker.GetDeathRecap().recentHits.empty());
 tracker.ResetSession();assert(tracker.GetDPSStats().dwTotalDamage==0);
 assert(tracker.GetDeathRecap().dwRecentTotalDamage==0);
 assert(tracker.GetSecondsSinceLastAction()==999.0f);
 tracker.OnDealDamage(1,100,0);now+=1000;tracker.SetDPSActive(false);
 assert(tracker.GetCombatTimeMs()==1000);
 now+=10000;assert(tracker.GetCombatTimeMs()==1000);
 tracker.SetDPSActive(true);now+=500;assert(tracker.GetCombatTimeMs()==1500);
 tracker.SetDPSActive(true);now+=500;assert(tracker.GetCombatTimeMs()==2000);
 tracker.ResetSession();now=0xfffffff0u;tracker.OnDealDamage(1,100,0);now=0x10u;
 assert(tracker.GetCombatTimeMs()==32);
 assert(tracker.GetSecondsSinceLastAction()>0.031f && tracker.GetSecondsSinceLastAction()<0.033f);
 tracker.ResetSession();now=0;tracker.OnTakeDamage(0,1,0);now=500;
 assert(tracker.GetSecondsSinceLastAction()==0.5f);
 puts("PASS: 64-bit DPS, pause exclusion, timer wrap, death/respawn and session reset");
}
'''
out=root/"build/combat-tracker-review-test";out.mkdir(parents=True,exist_ok=True)
(out/"test.cpp").write_text(prefix+without_includes("PythonCombatTracker.h")+
                           without_includes("PythonCombatTracker.cpp")+tests,encoding="utf-8")
subprocess.run(["cl","/nologo","/EHsc","/utf-8","test.cpp","/Fe:test.exe"],cwd=out,check=True)
subprocess.run([str(out/"test.exe")],cwd=out,check=True)
