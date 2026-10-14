#include "common/shout_guard.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
using namespace ShoutGuard;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
static bool A(std::unordered_map<uint32_t,Last>& t,uint32_t pid,const char* s,uint32_t now){return Allow(t,pid,s,std::strlen(s),now);}
int main(){
    std::unordered_map<uint32_t,Last> t;
    CHECK(A(t,1,"WTS 5x Seal Dust 10kk",1000));
    CHECK(!A(t,1,"wts 6x seal dust 9kk!!",2000));          // same advert, different numbers/case
    CHECK(A(t,2,"WTS 5x Seal Dust 10kk",2000));            // another character may shout it
    CHECK(A(t,1,"Parti ariyorum, buz zindani",3000));       // a different text is fine
    CHECK(A(t,1,"WTS 5x Seal Dust 10kk",3000+WindowMs));   // window passed
    CHECK(!A(t,1,"WTS 5x Seal Dust 10kk",3001+WindowMs));
    CHECK(Fingerprint("a b",3)==Fingerprint("AB",2) && Fingerprint("ab",2)!=Fingerprint("ac",2));
    std::puts("shout guard: normalized duplicate window per character passed");
    return 0;
}
