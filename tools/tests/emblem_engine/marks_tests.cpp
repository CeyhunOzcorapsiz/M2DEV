// Hüner Damgaları rules (common/skill_marks.h).
#include "common/skill_marks.h"
#include <cstdio>
#include <cstdlib>
using namespace SkillMark;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
int main(){
    uint8_t c=0;
    c=Set(c,0,2);c=Set(c,1,1);c=Set(c,2,2);
    CHECK(Get(c,0)==2 && Get(c,1)==1 && Get(c,2)==2 && c==38 && ValidChoices(c));
    CHECK(Has(c,Thrift) && Has(c,ShortBreath) && Has(c,SchoolMark) && !Has(c,Sharp) && !Has(c,Multi) && !Has(c,BloodPrice));
    c=Set(c,1,2);CHECK(Get(c,1)==2 && Has(c,Multi) && !Has(c,ShortBreath));    // change overwrites only its stage
    c=Set(c,0,0);CHECK(Get(c,0)==0 && Get(c,2)==2);
    CHECK(!ValidChoices(3) && !ValidChoices(0x40) && ValidChoices(0));            // matches the 014 CHECK constraint
    // One option per family split: every stage offers two different families.
    for(uint8_t s=0;s<Stages;++s)CHECK(FamilyOf(Options[s][0])!=FamilyOf(Options[s][1]));
    CHECK(FamilyOf(Sharp)==Power && FamilyOf(BloodPrice)==Power && FamilyOf(Thrift)==Rhythm && FamilyOf(Multi)==Area && FamilyOf(SchoolMark)==Focus);
    CHECK(DraftVnum(Power)==205500 && DraftVnum(Focus)==205503 && InkVnum==205510);
    for(uint8_t s=0;s<Stages;++s){CHECK(ChangeYang[s]>SelectYang[s]);if(s)CHECK(StageLevel[s]>StageLevel[s-1] && SelectYang[s]>SelectYang[s-1]);}
    CHECK(DraftDust/2==20 && StageLevel[2]==40 && BloodHpFloorPercent==20);
    Request r;CHECK(!Valid(r));r.sequence=1;r.skill=1;r.choice=1;CHECK(Valid(r));
    r.stage=3;CHECK(!Valid(r));r.stage=2;r.choice=3;CHECK(!Valid(r));r.choice=0;CHECK(!Valid(r));r.choice=2;r.skill=0;CHECK(!Valid(r));
    r.skill=5;r.length=12;CHECK(!Valid(r));
    std::puts("skill marks: 2-bit stage packing, schema parity, families, costs, packet passed");
    return 0;
}
