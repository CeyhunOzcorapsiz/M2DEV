// K17 dungeon stage goals (common/dungeon_flow.h).
#include "common/dungeon_flow.h"
#include <cstdio>
#include <cstdlib>
using namespace DungeonFlow;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    Goal g;g.kind=Monsters;g.target=3;
    CHECK(!Count(g,true,false) && g.progress==0);            // a stone is not a monster
    CHECK(!Count(g,false,true) && g.progress==0);            // nor is a boss
    CHECK(!Count(g,false,false) && !Count(g,false,false) && g.progress==2);
    CHECK(Count(g,false,false) && g.cleared && g.progress==3); // completes exactly once
    CHECK(!Count(g,false,false) && g.progress==3);           // later kills never re-fire the timer
    Goal s;s.kind=Stones;s.target=1;CHECK(Count(s,true,false));
    Goal b;b.kind=Bosses;b.target=1;CHECK(!Count(b,false,false) && Count(b,false,true));
    Goal none;CHECK(!Count(none,false,false) && none.progress==0);
    CHECK(ValidGoal(1,1) && ValidGoal(3,60000) && !ValidGoal(0,5) && !ValidGoal(4,5) && !ValidGoal(1,0) && !ValidGoal(1,60001));
    CHECK(AdvanceDelayMs==1500 && sizeof(Hud)==15);
    // K25 difficulty tiers.
    CHECK(ClampDifficulty(0)==Normal && ClampDifficulty(9)==Legend && ClampDifficulty(2)==Master);
    CHECK(ScaleDamage(1000,MonsterDamageBps[Normal])==1000 && ScaleDamage(1000,MonsterDamageBps[Master])==1500 && ScaleDamage(1000,MonsterDamageBps[Legend])==2500);
    CHECK(ScaleDamage(1000,MonsterTakenBps[Master])==400 && ScaleDamage(6000,MonsterTakenBps[Legend])==1000);
    CHECK(ScaleDamage(1,MonsterTakenBps[Legend])==1 && ScaleDamage(0,25000)==0 && ScaleDamage(2000000000,25000)==2147483647);
    std::puts("dungeon flow: kind matching, single completion, no re-fire, goal bounds, HUD layout, difficulty scaling passed");
    return 0;
}
