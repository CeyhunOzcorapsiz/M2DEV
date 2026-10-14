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
    std::puts("dungeon flow: kind matching, single completion, no re-fire, goal bounds, HUD layout passed");
    return 0;
}
