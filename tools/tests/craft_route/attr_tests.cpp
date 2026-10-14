// Efsun inceltme rules (common/attr_refine.h).
#include "common/attr_refine.h"
#include <cstdio>
#include <cstdlib>
using namespace AttrRefine;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    CHECK(Apply(10,12)==12 && Apply(10,8)==10 && Apply(10,10)==10 && Apply(-5,-7)==-5); // never worse
    CHECK(DustCost(0)==20 && DustCost(9)==110 && YangCost(0)==100000 && YangCost(9)==1000000);
    for(uint8_t u=1;u<Budget;++u)CHECK(DustCost(u)>DustCost(u-1) && YangCost(u)>YangCost(u-1));
    Request r;CHECK(!Valid(r));r.sequence=1;CHECK(Valid(r));r.line=5;CHECK(!Valid(r));r.line=4;r.action=3;CHECK(!Valid(r));
    r.action=Refine;r.length=13;CHECK(!Valid(r));
    CHECK(Budget==10 && sizeof(Result)==25);
    std::puts("attr refine: never-worse rule, rising costs, packet passed");
    return 0;
}
