// Zanaat Rotası K14 progress bar (common/craft_route.h).
#include "common/craft_route.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
using namespace CraftRoute;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    CHECK(PityGain(0)==1 && PityGain(-5)==1 && PityGain(30)==30 && PityGain(250)==100);
    CHECK(AfterFailure(0,30)==30 && AfterFailure(90,30)==100 && AfterFailure(-7,10)==10 && AfterFailure(100,50)==100);
    CHECK(!Guaranteed(99) && Guaranteed(100));
    // Bounded bad luck: a 30% step is guaranteed by attempt 5, a 1% step by attempt 101, a 100% step at once.
    CHECK(WorstCaseAttempts(30)==5 && WorstCaseAttempts(1)==101 && WorstCaseAttempts(100)==2 && WorstCaseAttempts(50)==3);
    char name[32];FlagName(name,sizeof(name),3);CHECK(std::strcmp(name,"craft_route.pity_3")==0);
    FlagName(name,sizeof(name),40);CHECK(std::strcmp(name,"craft_route.pity_9")==0);   // clamps
    char small[8];FlagName(small,sizeof(small),1);CHECK(std::strlen(small)==7);       // never overflows
    std::puts("craft route: pity gain/clamp, guarantee, bounded worst case, flag names passed");
    return 0;
}
