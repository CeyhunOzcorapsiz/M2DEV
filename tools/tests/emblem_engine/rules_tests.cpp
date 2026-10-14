// Mühür motoru pure rules (common/emblem_rules.h) and typed packet layout.
#include "common/emblem_rules.h"
#include "common/emblem_packets.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
using namespace Emblem;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
static bool Near(double a,double b){return a-b<1e-6 && b-a<1e-6;}
int main(){
    // Deterministic feed scaling (K14): +0 = lo, +5 = hi, out-of-range clamps.
    CHECK(Lerp(800,1500,0)==800 && Lerp(800,1500,5)==1500 && Lerp(800,1500,9)==1500 && Lerp(1000,2000,2)==1400);
    CHECK(Scale(1000,2500)==250 && Scale(-5,10000)==0 && Scale(2000000000,20000)==2147483647);
    // Resonance: 3 = small, 6 = mastery; the cap bonus never stacks twice.
    CHECK(ResonanceOf(2)==Resonance::None && ResonanceOf(3)==Resonance::Small && ResonanceOf(6)==Resonance::Mastery);
    CHECK(CapBonus(Resonance::Small)==1 && CapBonus(Resonance::Mastery)==1);
    // School <-> skill mapping matches tools/emblem/generate_seal_items.py (job = s/4, group = (s/2)%2+1).
    for(uint8_t s=0;s<SchoolCount;++s){CHECK(JobOf(s)==s/4);CHECK(GroupOf(s)==(s/2)%2+1);}
    CHECK(SkillOfSchool(0,1) && SkillOfSchool(1,5) && !SkillOfSchool(0,16) && SkillOfSchool(2,18) && SkillOfSchool(3,20));
    CHECK(SkillOfSchool(4,31) && SkillOfSchool(6,46) && SkillOfSchool(8,66) && SkillOfSchool(10,81) && SkillOfSchool(12,96) && SkillOfSchool(15,111));
    CHECK(!SkillOfSchool(16,1) && KindOf(9)==Kind::Physical && KindOf(10)==Kind::Magic);
    for(auto r:CoreDamage)CHECK(r.lo<=r.hi && r.lo>0);
    // Supports act only on their school's skills, with floors.
    Build b;b.core=0;b.present[0][Core]=1;b.present[0][Focus]=6;b.present[0][Flow]=1;b.present[0][Momentum]=6;b.present[0][Horizon]=4;
    auto s=SupportsFor(b,1);
    CHECK(s.damageBps==1500 && s.spBps==1500 && s.cooldownBps==2000 && s.radiusBps==1600 && s.extraTargets==2);
    CHECK(SupportsFor(b,16).damageBps==0);                         // other subclass untouched
    b.present[1][Flow]=6;b.present[1][Momentum]=6;                 // second school, same subclass skills
    auto both=SupportsFor(b,1);CHECK(both.spBps==4500 && both.cooldownBps==4000);
    b.present[2][Flow]=6;CHECK(SupportsFor(b,1).spBps==4500);      // group 2 school does not touch skill 1
    CHECK(b.Count(0)==5 && b.Has(0,Core) && !b.Has(5,Core) && !b.Has(16,Core) && b.Feed(0,Focus)==5);
    Build w;for(uint8_t i=0;i<SchoolCount;++i)w.present[i][Bulwark]=6;CHECK(BulwarkBps(w)==1000);
    CHECK(ApplyReduction(10000,4000,1000)==6000 && ApplyReduction(1200,5000,1000)==1000 && ApplyReduction(800,5000,1000)==1000);
    CHECK(Build{}.Empty() && !b.Empty());
    // Tempo windows (server clock).
    CHECK(TempoWave(0)==-1 && TempoWave(300)==0 && TempoWave(549)==0 && TempoWave(550)==-1 && TempoWave(700)==1 && TempoWave(1249)==2 && TempoWave(1250)==-1);
    // Geometry.
    CHECK(Near(SegmentDist({0,50},{0,0},{100,0}),50) && Near(SegmentDist({150,0},{0,0},{100,0}),50));
    Point x;CHECK(Intersect({0,0},{100,100},{0,100},{100,0},x) && Near(x.x,50) && Near(x.y,50));
    CHECK(!Intersect({0,0},{10,0},{0,5},{10,5},x));
    CHECK(Near(SeparationDeg({0,0},{100,0},{-100,0}),180) && Near(SeparationDeg({0,0},{100,0},{0,100}),90));
    // Rotation 0 faces +y (GetDeltaByDegree: x=sin, y=cos).
    CHECK(InCone({0,0},0,30,600,{0,500}) && !InCone({0,0},0,30,600,{500,0}) && !InCone({0,0},0,30,600,{0,700}) && InCone({0,0},90,30,600,{500,10}));
    CHECK(InTriangle({1,1},{0,0},{10,0},{0,10}) && !InTriangle({9,9},{0,0},{10,0},{0,10}));
    // Oaths (K9).
    HarmonyState h;HarmonyCast(h,1,0);HarmonyCast(h,2,100);HarmonyCast(h,3,200);CHECK(h.stacks==3);
    HarmonyCast(h,3,300);CHECK(h.stacks==0 && h.brokenUntil==5300);  // repeat breaks: 5 s penitence
    HarmonyCast(h,4,1000);CHECK(h.stacks==0);HarmonyCast(h,5,5300);CHECK(h.stacks==1);
    for(int i=0;i<10;++i)HarmonyCast(h,uint32_t(10+i),6000+i);CHECK(h.stacks==4);
    CHECK(MeasureKept(40,100) && MeasureKept(70,100) && !MeasureKept(39,100) && !MeasureKept(71,100) && !MeasureKept(0,0));
    PatienceState p;p.lastSkill=1000;CHECK(!PatienceReady(p,5000));p.hitSince=true;CHECK(!PatienceReady(p,3999) && PatienceReady(p,4000));
    p.lastProc=4000;CHECK(!PatienceReady(p,6999) && PatienceReady(p,7000));
    CHECK(SingleBreathKept(0,false,10) && !SingleBreathKept(1000,true,60999) && SingleBreathKept(1000,true,61000));
    CHECK(!FlawlessKept(0,false,29999,0) && FlawlessKept(0,false,30000,0) && !FlawlessKept(40000,true,69999,0));
    CHECK(OathGrace[SingleBreath].lo==800 && OathGrace[Flawless].hi==2500);
    // Companion roles (K11).
    Build c;CHECK(c.Empty());c.companion=Guardian;CHECK(!c.Empty());
    CHECK(GuardianShieldBps(0)==200 && GuardianShieldBps(5)==400 && HunterDamageBps(5)==2500);
    CHECK(CollectorLootRange(0)==4000 && CollectorLootRange(5)==5000 && BaseLootRange==3000);
    // Saat oath and Kâşif compass.
    CHECK(HourInTime(100,180) && HourInTime(180,180) && !HourInTime(181,180) && !HourInTime(10,0));
    CHECK(std::strcmp(Compass(0,-100),"kuzey")==0 && std::strcmp(Compass(100,0),"dogu")==0 && std::strcmp(Compass(0,100),"guney")==0 && std::strcmp(Compass(-100,-100),"kuzeybati")==0);
    // Typed packets (K3).
    EmblemNet::Input in;CHECK(!EmblemNet::Valid(in));in.sequence=1;in.action=EmblemNet::TempoStrike;CHECK(EmblemNet::Valid(in));
    in.action=3;CHECK(!EmblemNet::Valid(in));in.action=EmblemNet::CurrentShieldMode;in.length=10;CHECK(!EmblemNet::Valid(in));
    CHECK(sizeof(EmblemNet::State)==19 && sizeof(EmblemNet::Vfx)==20);
    std::puts("emblem rules: feed scaling, resonance, school/skill map, supports+floors, bulwark cap, tempo windows, geometry, oaths, companion roles, hour, compass, packets passed");
    return 0;
}
