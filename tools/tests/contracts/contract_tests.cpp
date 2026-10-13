// Rota Sözleşmeleri rules (common/contracts.h): deterministic offers, rewards shown up front.
#include "common/contracts.h"
#include <cstdio>
#include <cstdlib>
using namespace Contract;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
static bool Same(const Offer& a,const Offer& b){return a.kind==b.kind && a.target==b.target && a.rewardVnum==b.rewardVnum && a.rewardCount==b.rewardCount;}
int main(){
    const uint32_t day=DayOf(1792000000u);
    for(uint32_t pid=1;pid<400;pid+=7)
        for(uint8_t f=0;f<FamilyCount;++f)
            for(uint8_t s=0;s<SlotCount;++s){
                const Offer a=MakeOffer(pid,day,f,s,1,2),b=MakeOffer(pid,day,f,s,1,2);
                CHECK(Same(a,b));                                        // relog shows the same offer: no reroll
                CHECK(a.kind!=NoKind && a.target>0 && a.rewardVnum && a.rewardCount>=1 && a.rewardCount<=200);
                if(f==Dungeon && s==0){                                  // a named support seal of the own subclass
                    const uint32_t idx=a.rewardVnum-SealBase,school=idx/10,role=idx%10;
                    CHECK(school/4==1 && (school/2)%2+1==2 && role>=1 && role<=5);
                }
            }
    // Offers change with the day (fresh choice tomorrow) but not within the day.
    int changed=0;for(uint32_t pid=1;pid<50;++pid)changed+=!Same(MakeOffer(pid,day,Hunt,0,0,1),MakeOffer(pid,day+1,Hunt,0,0,1));
    CHECK(changed>10);
    CHECK(MakeOffer(5,day,Dungeon,0,0,0).rewardVnum==DustVnum);         // no skill group yet: dust instead of a seal
    CHECK(Vary(100,0)==90 && Vary(100,20)==110 && Vary(150,10)==150);
    CHECK(DoneBit(0,0)==1 && DoneBit(5,1)==(1<<11));
    CHECK(DayOf(86399)==0 && DayOf(86400)==1);
    Request r;r.sequence=1;CHECK(Valid(r));r.family=6;CHECK(!Valid(r));r.action=Claim;CHECK(Valid(r));r.action=5;CHECK(!Valid(r));
    r.action=Accept;r.family=0;r.slot=2;CHECK(!Valid(r));r.slot=1;r.length=12;CHECK(!Valid(r));
    std::puts("contracts: deterministic offers (no reroll), daily change, own-subclass seal reward, bounds, packet passed");
    return 0;
}
