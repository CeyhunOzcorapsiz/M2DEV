// K6 Ustalık Yazıtı (common/mastery_inscription.h).
#include "common/mastery_inscription.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
using namespace Mastery;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    CHECK(Effective(0,2)==0 && Effective(-1,2)==-1);              // unlearned skills gain nothing
    CHECK(Effective(20,2)==22 && Effective(40,2)==42 && Effective(40,0)==40 && Effective(40,-3)==40);
    CHECK(Effective(49,2)==50 && Effective(40,99)==50);            // effective cap 50 with any bonus
    CHECK(ExtendedPower(90,100,42)==120 && ExtendedPower(90,100,50)==200 && ExtendedPower(100,100,41)==101 && ExtendedPower(90,100,40)==100);
    CHECK(std::strcmp(FlagName(0,1),"mastery.inscription_0_1")==0 && std::strcmp(FlagName(3,2),"mastery.inscription_3_2")==0);
    CHECK(!FlagName(0,0) && !FlagName(4,1) && !FlagName(-1,1) && !FlagName(1,3));
    CHECK(InscriptionVnum==205520 && Bonus==2 && EffectiveCap==50);
    std::puts("mastery inscription: effective level, cap 50, extended power, flags passed");
    return 0;
}
