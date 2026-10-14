// Pazar Aynası+ price history summary (common/market_history.h).
#include "common/market_history.h"
#include <cstdio>
#include <cstdlib>
using namespace MarketHistory;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    std::vector<Sale> s={{0,100},{0,300},{0,200},{0,1000000},{1,50},{1,70},{8,999},{40,5}};
    auto week=Summarize(s,7);
    CHECK(week.size()==2);
    CHECK(week[0].daysAgo==0 && week[0].volume==4 && week[0].median==200);  // one troll price cannot move the median
    CHECK(week[1].daysAgo==1 && week[1].volume==2 && week[1].median==50);   // lower median for even counts
    auto month=Summarize(s,30);CHECK(month.size()==3 && month[2].daysAgo==8 && month[2].median==999);
    CHECK(Summarize({{0,0},{0,-5}},7).empty());                              // non-positive unit prices are dropped
    CHECK(Summarize({},30).empty());
    Request r;CHECK(!Valid(r));r.sequence=1;r.vnum=27001;CHECK(Valid(r));r.days=30;CHECK(Valid(r));r.days=8;CHECK(!Valid(r));
    r.days=7;r.vnum=0;CHECK(!Valid(r));
    CHECK(sizeof(Result)==344 && RequestCooldownMs==1000);
    std::puts("market history: daily lower median, volume, window, bad rows, packet passed");
    return 0;
}
