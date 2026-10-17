"""Compile and execute the production discovery handler with fake character IO.

Run from a Visual Studio x64 developer environment. No DB/server is started.
"""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[2]
source = (root / "m2dev-server-src/src/game/cmd_general.cpp").read_text(encoding="utf-8")
start = source.index("struct TDiscoveryZone")
body = source[start:]
assert body.rstrip().endswith("}"), "Review changed handler boundary before generating harness"
prefix = r'''
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
using BYTE = unsigned char;
constexpr int CHAT_TYPE_INFO = 1;
#define LC_TEXT(x) x
#define ACMD(name) void name(Character* ch, const char* argument)
int clockNow = 1800000000;
int get_global_time() { return clockNow; }
void one_argument(const char* input, char* out, size_t count) { std::snprintf(out,count,"%s",input); }
void str_to_number(int& value, const char* input) { value = std::atoi(input); }
struct Character {
 bool dead=false, observer=false, allowed=true, hack=false, dungeon=false, warpOK=true;
 int level=120, empire=1, warps=0;
 std::map<std::string,int> flags;
 bool IsDead(){return dead;} bool IsObserverMode(){return observer;}
 bool CanWarp(){return allowed;} bool IsHack(){return hack;} bool GetDungeon(){return dungeon;}
 int GetLevel(){return level;} BYTE GetEmpire(){return BYTE(empire);}
 int GetQuestFlag(const char* key){return flags[key];}
 void SetQuestFlag(const char* key,int v){flags[key]=v;}
 template<typename... Args> void ChatPacket(int,const char*,Args...){}
 bool WarpSet(long,long){++warps;return warpOK;}
};
'''
tests = r'''
int main() {
 do_discovery_warp(nullptr,"1");
 for(int id : {17,18,23,30,31,32,33,34,40,41}) {
  Character c; const auto arg=std::to_string(id); do_discovery_warp(&c,arg.c_str()); assert(c.warps==0);
 }
 for(int kind=0;kind<5;++kind) {
  Character c; if(kind==0)c.dead=true;if(kind==1)c.observer=true;if(kind==2)c.allowed=false;
  if(kind==3)c.hack=true;if(kind==4)c.dungeon=true;
  do_discovery_warp(&c,"1"); assert(c.warps==0);
 }
 Character c; c.level=1;do_discovery_warp(&c,"10");assert(c.warps==0);
 do_discovery_warp(&c,"999");assert(c.warps==0);
 do_discovery_warp(&c,"1");assert(c.warps==1);
 do_discovery_warp(&c,"1");assert(c.warps==1);
 clockNow+=5;do_discovery_warp(&c,"1");assert(c.warps==2);
 Character failed; failed.warpOK=false;do_discovery_warp(&failed,"1");
 assert(failed.GetQuestFlag("discovery_warp.cooldown_until_v2")==0);
 Character old;old.flags["discovery_warp.cooldown"]=2147483647;do_discovery_warp(&old,"1");assert(old.warps==1);
 puts("PASS: restricted entries, state guards, level, cooldown, failed warp and legacy timer");
}
'''
out = root / "build/discovery-review-test"
out.mkdir(parents=True, exist_ok=True)
(out / "test.cpp").write_text(prefix + body + tests, encoding="utf-8")
subprocess.run(["cl", "/nologo", "/EHsc", "/utf-8", "test.cpp", "/Fe:test.exe"], cwd=out, check=True)
subprocess.run([str(out / "test.exe")], cwd=out, check=True)
