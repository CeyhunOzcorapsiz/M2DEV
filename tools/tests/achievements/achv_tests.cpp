// K26 achievements (common/achievements.h).
#include "common/achievements.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
using namespace Achievement;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    for(uint8_t i=0;i<Count;++i){
        CHECK(Table[i].target>0 && Table[i].points>0 && Table[i].rewardCount>0 && Table[i].counter<CounterCount);
        for(uint8_t j=0;j<i;++j){
            CHECK(std::strcmp(Table[i].key,Table[j].key)!=0);
            if(Table[j].counter==Table[i].counter)CHECK(Table[i].target>Table[j].target); // tiers rise
        }
    }
    uint32_t c[CounterCount]={};CHECK(!Reached(c,0));c[Monsters]=1000;CHECK(Reached(c,0) && !Reached(c,1) && !Reached(c,Count));
    CHECK(Saturate(0xFFFFFFF0u,100)==0xFFFFFFFFu && Saturate(5,5)==10);
    Request r;r.sequence=1;CHECK(Valid(r));r.action=Claim;r.index=Count;CHECK(!Valid(r));r.index=0;CHECK(Valid(r));r.action=3;CHECK(!Valid(r));
    std::puts("achievements: unique keys, rising tiers, reach, saturation, packet passed");
    return 0;
}
