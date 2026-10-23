// Rün Çemberi pure rules (common/rune_rules.h, K29).
#include "common/rune_rules.h"
#include <cstdio>
#include <cstdlib>
using namespace Rune;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
static uint16_t Id(const char* key){for(const auto& d:Defs)if(!std::strcmp(d.key,key))return d.id;std::fprintf(stderr,"no rune %s\n",key);std::exit(1);}
static int Count(const Fires& f,const char* key){int n=0;for(uint8_t i=0;i<f.n;++i)if(!std::strcmp(f.f[i].def->key,key))++n;return n;}
static Circle Make(std::initializer_list<const char*> keys){Circle c;uint8_t i=0;for(auto k:keys){c.slot[i++].rune=k?Id(k):0;}return c;}

int main(){
    // Catalogue lookups and vnum range.
    CHECK(DefCount==12 && Find(Id("flint")) && !Find(999));
    CHECK(FromVnum(VnumOf(Id("harvest")))->id==Id("harvest") && !FromVnum(VnumBase-1) && !FromVnum(VnumLast+1));
    for(const auto& d:Defs){
        CHECK(d.effect.action!=Action::None);
        CHECK(d.skillRune==(d.trigger==Trigger::None));
        if(!d.skillRune)CHECK(d.awaken.action!=Action::None);
        if(d.trigger==Trigger::Signal)CHECK(d.need!=Signal::None && d.count>=1);
    }
    // Awakening levels.
    CHECK(LevelOf(0)==1 && LevelOf(19)==1 && LevelOf(20)==2 && LevelOf(299)==4 && LevelOf(300)==MaxLevel && LevelOf(99999)==MaxLevel);
    // Ring neighbours.
    CHECK(Left(0)==5 && Right(5)==0 && Left(3)==2 && Right(3)==4);

    // Placement: skill runes and duplicates are refused.
    Circle c=Make({"flint"});
    CHECK(CanPlace(c,1,Id("chain_striker"))==Place::Ok && CanPlace(c,1,Id("flint"))==Place::Duplicate);
    CHECK(CanPlace(c,0,Id("flint"))==Place::Ok && CanPlace(c,6,Id("flint"))==Place::BadSlot);
    CHECK(CanPlace(c,1,Id("broken_mirror"))==Place::SkillRune && CanPlace(c,1,4242)==Place::Unknown);

    // Chain: Flint (crit) -> 3 sparks -> Chain Striker -> echo -> Pull Stone.
    c=Make({"flint","chain_striker","pull_stone"});
    uint32_t now=1000;
    for(int crit=1;crit<=3;++crit){
        Fires f;Dispatch(c,Trigger::Crit,now,f);
        CHECK(Count(f,"flint")==1);
        CHECK(Count(f,"chain_striker")==(crit==3?1:0));
        CHECK(Count(f,"pull_stone")==(crit==3?1:0));
        if(crit==3){CHECK(f.f[1].depth==1 && f.f[2].depth==2);}
        now+=100;
    }
    CHECK(c.slot[1].counter==0);
    // Signals reach neighbours only: the same runes in another order break the chain.
    c=Make({"chain_striker","pull_stone",nullptr,"flint"});
    for(int i=0;i<5;++i){Fires f;Dispatch(c,Trigger::Crit,now+=10,f);CHECK(Count(f,"chain_striker")==0);}
    // Slot 5 and slot 0 are neighbours (the circle closes).
    c=Make({"chain_striker",nullptr,nullptr,nullptr,nullptr,"flint"});
    {Fires f;for(int i=0;i<3;++i){Fires g;Dispatch(c,Trigger::Crit,now+=10,g);f=g;}CHECK(Count(f,"chain_striker")==1);}

    // Internal cooldown: Chain Striker (800 ms) keeps its counter full and fires when ready.
    c=Make({"flint","chain_striker"});
    now=10000;
    for(int i=0;i<3;++i){Fires f;Dispatch(c,Trigger::Crit,now,f);}            // fires on the 3rd
    CHECK(c.slot[1].readyAt==10800);
    for(int i=0;i<3;++i){Fires f;Dispatch(c,Trigger::Crit,now+100,f);CHECK(Count(f,"chain_striker")==0);}
    CHECK(c.slot[1].counter==3);                                              // capped while waiting
    {Fires f;Dispatch(c,Trigger::Crit,10800,f);CHECK(Count(f,"chain_striker")==1);}
    // Flint has no cooldown; Echo Stone (4 s) does.
    c=Make({"echo_stone","pull_stone"});
    {Fires f;Dispatch(c,Trigger::SkillCast,20000,f);CHECK(Count(f,"echo_stone")==1 && Count(f,"pull_stone")==1);}
    {Fires f;Dispatch(c,Trigger::SkillCast,21000,f);CHECK(f.n==0);}
    {Fires f;Dispatch(c,Trigger::SkillCast,22000,f);CHECK(f.n==0);}                                        // echo still cooling
    {Fires f;Dispatch(c,Trigger::SkillCast,24000,f);CHECK(Count(f,"echo_stone")==1 && Count(f,"pull_stone")==1);} // both ready again
    // Kill loop: Harvest -> 5 essence -> Essence Burst -> pulse -> Pulse Shield.
    c=Make({"harvest","essence_burst","pulse_shield"});
    now=30000;
    for(int k=1;k<=5;++k){Fires f;Dispatch(c,Trigger::Kill,now+=50,f);CHECK(Count(f,"essence_burst")==(k==5) && Count(f,"pulse_shield")==(k==5));}
    // Conditional emit: Shadow Dagger's spark is emitted by the game only when its hit crits.
    c=Make({"mist_step","shadow_dagger","chain_striker"});
    {Fires f;Dispatch(c,Trigger::DodgeOrBlock,40000,f);CHECK(Count(f,"mist_step")==1 && Count(f,"shadow_dagger")==1 && c.slot[2].counter==0);
     Emit(c,1,Signal::Spark,f.f[1].depth,40000,f);CHECK(c.slot[2].counter==1);}
    // Depth limit: a signal born deeper than MaxDepth goes nowhere.
    c=Make({"flint","pull_stone"});
    {Fires f;Emit(c,0,Signal::Echo,MaxDepth,50000,f);CHECK(f.n==0);Emit(c,0,Signal::Echo,MaxDepth-1,50000,f);CHECK(Count(f,"pull_stone")==1);}
    // Triggers that are not events do nothing.
    {Fires f;Dispatch(c,Trigger::Signal,1,f);Dispatch(c,Trigger::None,1,f);CHECK(f.n==0);}

    // Awakening: after enough fires the rune reports its second mechanic.
    c=Make({"flint"});
    for(uint32_t i=0;i<MaxXp-1;++i){Fires f;Dispatch(c,Trigger::Crit,60000+i,f);CHECK(!f.f[0].awakened);}
    {Fires f;Dispatch(c,Trigger::Crit,70000,f);CHECK(f.f[0].awakened && c.slot[0].Level()==MaxLevel);}
    {Fires f;Dispatch(c,Trigger::Crit,70001,f);CHECK(c.slot[0].xp==MaxXp);}

    // Persistence: round trip, exact length, unknown/duplicate/skill runes rejected, xp clamped.
    c=Make({"flint","chain_striker",nullptr,"harvest"});c.slot[0].xp=77;c.slot[3].xp=999999;c.slot[0].counter=2;c.slot[0].readyAt=5;
    uint8_t blob[BlobSize];Encode(c,blob);
    Circle d;CHECK(Decode(blob,BlobSize,d));
    CHECK(d.slot[0].rune==Id("flint") && d.slot[0].xp==77 && d.slot[0].counter==0 && d.slot[0].readyAt==0);
    CHECK(d.slot[2].rune==0 && d.slot[3].xp==MaxXp);
    CHECK(!Decode(blob,BlobSize-1,d) && d.Empty() && !Decode(nullptr,BlobSize,d) && !Decode(blob,BlobSize+1,d));
    uint8_t bad[BlobSize];std::memcpy(bad,blob,BlobSize);bad[0]=9;CHECK(!Decode(bad,BlobSize,d));
    std::memcpy(bad,blob,BlobSize);bad[1+6]=bad[1];bad[2+6]=bad[2];CHECK(!Decode(bad,BlobSize,d));            // duplicate
    std::memcpy(bad,blob,BlobSize);bad[1]=uint8_t(Id("flood"));bad[2]=0;CHECK(!Decode(bad,BlobSize,d));       // skill rune
    std::memcpy(bad,blob,BlobSize);bad[1]=0xFF;bad[2]=0x0F;CHECK(!Decode(bad,BlobSize,d));                    // unknown
    // Drops: dungeon and boss content only, skill runes from Usta upwards, kings double.
    CHECK(Drops(0,0,false).circle==0 && Drops(0,4,false).circle==500 && Drops(0,5,false).circle==1000 && Drops(0,4,false).skill==0);
    CHECK(Drops(1,0,false).circle==100 && Drops(1,4,false).circle==2000 && Drops(1,4,false).skill==0);
    CHECK(Drops(2,4,false).skill==1500 && Drops(3,4,false).circle==3000 && Drops(3,5,false).circle==6000 && Drops(3,5,false).skill==5000);
    CHECK(Drops(3,5,true).circle==0 && Drops(9,4,false).circle==3000);
    {int circle=0,skill=0;for(uint32_t n=0;n<200;++n){const Def* c=Find(PickRune(false,n));const Def* s=Find(PickRune(true,n));
        CHECK(c && !c->skillRune && s && s->skillRune);circle+=c->id==Id("flint");skill+=s->id==Id("flood");}
     CHECK(circle>=20 && skill>=60);}                                              // every rune is reachable
    // Dust: feeding stops at MaxXp and never spends more than offered.
    CHECK(!FromVnum(DustVnum) && DustVnum>VnumOf(Id("seal_ring")));
    CHECK(FeedDust(0,1000)==MaxXp/XpPerDust && FeedDust(0,3)==3 && FeedDust(MaxXp,50)==0 && FeedDust(MaxXp-1,50)==1);
    CHECK(FedXp(0,3)==3*XpPerDust && FedXp(MaxXp-1,1)==MaxXp && FedXp(0,0xFFFFFFFFu)==MaxXp);
    std::puts("rune circle rules ok");
    return 0;
}
