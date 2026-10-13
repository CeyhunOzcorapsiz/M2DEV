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
    // Craft packet and economy (slice 3).
    CraftRequest cr;CHECK(!Valid(cr));cr.sequence=1;CHECK(Valid(cr));cr.slot=14;CHECK(!Valid(cr));cr.slot=13;CHECK(Valid(cr));
    cr.action=0;CHECK(!Valid(cr));cr.action=5;CHECK(!Valid(cr));cr.action=Unlock;cr.length=11;CHECK(!Valid(cr));
    CHECK(SalvageDust(0,1,0,false)==40 && SalvageDust(0,2,0,false)==20 && SalvageDust(1,1,0,false)==60 && SalvageDust(3,0,0,false)==25);
    CHECK(SalvageDust(0,2,5,false)==20+5+12+25+50+100);  // half of 10/25/50/100/200 (integer halves)
    CHECK(SalvageDust(0,2,5,true)==(20+5+12+25+50+100)/2);
    CHECK(SalvageDust(0,2,200,false)==SalvageDust(0,2,5,false)); // corrupt feed level clamps
    uint32_t spent=0;for(uint8_t i=0;i<MaxFeed;++i)spent+=FeedDust[i];
    CHECK(SalvageDust(0,2,5,false)<20+spent);              // salvage never refunds more than the feed cost (no dust loop)
    // Loadouts (slice 4).
    LoadoutRequest lr;CHECK(!Valid(lr));lr.sequence=1;CHECK(Valid(lr));lr.index=3;CHECK(!Valid(lr));lr.index=2;lr.action=LoadoutSave;CHECK(Valid(lr));
    lr.action=3;CHECK(!Valid(lr));lr.action=LoadoutApply;lr.length=12;CHECK(!Valid(lr));
    CHECK(LoadoutReplySlot(2,0)==2 && LoadoutReplySlot(1,14)==(1|(14<<4)) && LoadoutReplySlot(0,40)==(15<<4));
    std::puts("seal vault rules: categories, class lock, single core/heavy oath, duplicates, memory lock, packet, craft, loadout passed");
    return 0;
}
