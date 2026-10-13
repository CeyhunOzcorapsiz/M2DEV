// Production common/seal_vault.h: slot categories, class lock, single core, single heavy oath, duplicates, memory lock.
#include <cstdio>
#include <cstdlib>
#include "common/seal_vault.h"
using namespace SealVault;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
static Seal MakeSchool(uint32_t vnum,int school,int role,int job,int group){Seal s;s.vnum=vnum;s.category=Category::School;s.v0=school;s.v1=role;s.v2=job;s.v3=group;return s;}
static Seal MakeOath(uint32_t vnum,int heavy){Seal s;s.vnum=vnum;s.category=Category::Oath;s.v1=heavy;return s;}
int main(){
    Slots slots{};
    CHECK(Check(slots,0,1)==Ok);
    for(int r=0;r<6;++r)slots[r]=MakeSchool(205000+r,0,r==0?1:2,0,1);
    CHECK(Check(slots,0,1)==Ok);
    CHECK(Resonance(slots)[0]==6);
    CHECK(Check(slots,1,1)==WrongClass);                 // ninja cannot wear warrior seals
    CHECK(Check(slots,0,2)==WrongClass);                 // other subclass
    CHECK(Check(slots,0,0)==WrongClass);                 // no skill group yet
    auto two=slots;two[1]=MakeSchool(205010,1,1,0,1);       // second core (school 1)
    CHECK(Check(two,0,1)==SecondCore);
    auto dup=slots;dup[2]=dup[1];
    CHECK(Check(dup,0,1)==DuplicateSeal);
    auto wrong=slots;wrong[6]=MakeSchool(205002,0,2,0,1);   // school seal in an oath slot
    CHECK(Check(wrong,0,1)==WrongSlot);
    slots[6]=MakeOath(205208,1);slots[7]=MakeOath(205200,0);
    CHECK(Check(slots,0,1)==Ok);
    auto heavy=slots;heavy[8]=MakeOath(205209,1);
    CHECK(Check(heavy,0,1)==SecondHeavyOath);
    auto memory=slots;Seal m;m.vnum=205400;m.category=Category::Memory;memory[9]=m;
    CHECK(Check(memory,0,1)==SlotLocked);
    Seal c;c.vnum=205300;c.category=Category::Companion;slots[13]=c;
    CHECK(Check(slots,0,1)==Ok);
    Request r;CHECK(!Valid(r));r.sequence=1;CHECK(Valid(r));r.slot=14;CHECK(!Valid(r));r.slot=13;r.action=3;CHECK(!Valid(r));
    std::puts("seal vault rules: categories, class lock, single core/heavy oath, duplicates, memory lock, packet passed");
    return 0;
}
