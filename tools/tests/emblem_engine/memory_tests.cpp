// K10/K22 Memories (common/memories.h).
#include "common/memories.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <set>
using namespace Memory;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    std::set<uint32_t> seen;
    for(uint8_t i=0;i<Count;++i){
        const Def& d=Table[i];
        CHECK(d.key && d.bosses[0]);
        for(uint32_t b:d.bosses)if(b){CHECK(seen.insert(b).second);CHECK(OfBoss(b)==i);} // a boss belongs to one memory
        for(int t=1;t<Tiers;++t){CHECK(d.valueA[t]>d.valueA[t-1]);CHECK(d.valueB[t]>d.valueB[t-1]);}     // tiers rise
        CHECK(d.valueA[2]<=8 && d.valueB[2]<=20 && d.pointA!=d.pointB);
    }
    CHECK(OfBoss(691)==0 && OfBoss(1191)==4 && OfBoss(101)==NoMemory && OfBoss(0)==NoMemory);
    uint32_t t=0;t=WithTier(t,4,1);CHECK(TierOf(t,4)==1);t=WithTier(t,4,3);CHECK(TierOf(t,4)==3);
    t=WithTier(t,4,1);CHECK(TierOf(t,4)==3);                       // never downgrades
    t=WithTier(t,15,2);CHECK(TierOf(t,15)==2 && TierOf(t,14)==0 && TierOf(t,16)==0);
    Request r;r.sequence=1;CHECK(Valid(r));r.action=Equip;CHECK(!Valid(r));r.memory=15;CHECK(Valid(r));r.slot=4;CHECK(!Valid(r));
    r.slot=3;r.action=4;CHECK(!Valid(r));
    CHECK(sizeof(Info)==17);
    std::puts("memories: unique boss map, rising tiers, no downgrade, packet passed");
    return 0;
}
