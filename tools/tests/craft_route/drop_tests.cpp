// K27 drop sources (common/seal_drops.h).
#include "common/seal_drops.h"
#include <cstdio>
#include <cstdlib>
using namespace SealDrops;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    CHECK(Classify(true,0,0)==Stone && Classify(false,5,0)==King && Classify(false,4,-40)==Boss && Classify(false,0,0)==Monster);
    CHECK(Classify(false,0,-16)==Ignore && Classify(false,1,31)==Ignore);          // far below/above the killer: nothing
    for(uint8_t job=0;job<4;++job)for(uint8_t g=1;g<=2;++g)for(uint32_t a=0;a<2;++a)for(uint32_t b=0;b<30;++b){
        const uint32_t v=SealFor(job,g,a,b),idx=v-SealBase,school=idx/10,role=idx%10;
        CHECK(school/4==job && (school/2)%2+1==g && role<=5);                        // always the killer's own subclass
    }
    int cores=0;for(uint32_t b=0;b<30;++b)cores+=SealFor(0,1,0,b)%10==0;CHECK(cores==5); // 1 in 6 is a core
    CHECK(!CanRollSeal(0,0) && !CanRollSeal(4,1) && CanRollSeal(3,2));
    CHECK(Table[Stone].dust==10000 && Table[Monster].seal==0 && Table[Boss].inscription==0 && Table[King].inscription>0);
    for(const Rates& r:Table)CHECK(r.dustMin<=r.dustMax);
    std::puts("seal drops: classification, own-subclass seals, core share, rate sanity passed");
    return 0;
}
