#pragma once
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
// Mühür motoru (Revizyon 05, K7/K9/K13): pure, unit-tested rules. The game side only feeds
// server time, positions and equipped seals; nothing here trusts the client.
// Units: basis points (10000 = 100%), milliseconds, world units.
namespace Emblem {
#ifdef ENABLE_EMBLEM_V2
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint8_t SchoolCount=16,RoleCount=6,MaxFeed=5,OathCount=11;
enum Role:uint8_t {Core=0,Focus=1,Flow=2,Horizon=3,Momentum=4,Bulwark=5};
enum class Kind:uint8_t {Physical,Magic};

// Deterministic scaling (K14): a seal's value moves from lo (+0) to hi (+5) with feeding; no roll.
constexpr int32_t Lerp(int32_t lo,int32_t hi,uint8_t feed){return lo+int32_t((int64_t(hi)-lo)*(feed>MaxFeed?MaxFeed:feed)/MaxFeed);}
constexpr int32_t Scale(int32_t value,int32_t bps){
    const int64_t v=int64_t(value)*bps/10000;
    return v>(std::numeric_limits<int32_t>::max)()?(std::numeric_limits<int32_t>::max)():v<0?0:int32_t(v);
}

// --- Equipped build --------------------------------------------------------------------
// present[school][role] = feed+1 (0 = not worn). Duplicate seals are rejected by SealVault::Check.
struct Build {
    std::array<std::array<uint8_t,RoleCount>,SchoolCount> present{};
    std::array<uint8_t,OathCount> oath{}; // feed+1
    int8_t core=-1;                       // school of the worn core
    int8_t companion=-1;                  // K11 role of the worn companion seal
    uint8_t companionFeed=0;
    bool Has(uint8_t school,uint8_t role)const{return school<SchoolCount && role<RoleCount && present[school][role];}
    uint8_t Feed(uint8_t school,uint8_t role)const{return Has(school,role)?uint8_t(present[school][role]-1):0;}
    uint8_t Count(uint8_t school)const{uint8_t n=0;for(auto p:present[school])n+=p?1:0;return n;}
    bool HasOath(uint8_t i)const{return i<OathCount && oath[i];}
    uint8_t OathFeed(uint8_t i)const{return HasOath(i)?uint8_t(oath[i]-1):0;}
    bool Empty()const{if(core>=0 || companion>=0)return false;for(auto& s:present)for(auto p:s)if(p)return false;for(auto o:oath)if(o)return false;return true;}
};
// K7: 3 pieces = main resource cap +1; 6 pieces = mastery, which supersedes (never stacks with) the 3-piece.
enum class Resonance:uint8_t {None,Small,Mastery};
constexpr Resonance ResonanceOf(uint8_t count){return count>=6?Resonance::Mastery:count>=3?Resonance::Small:Resonance::None;}
constexpr uint8_t CapBonus(Resonance r){return r==Resonance::None?0:1;} // mastery keeps the +1 (upper version of the 3-piece)

// --- Skills per school -----------------------------------------------------------------
// School index = job*4 + (group-1)*2 + n (see tools/emblem/generate_seal_items.py).
struct SchoolSkills {uint8_t job,group;uint8_t skills[6];};
constexpr SchoolSkills Skills[4][2]={
    {{0,1,{1,2,3,4,5,0}},{0,2,{16,17,18,19,20,0}}},
    {{1,1,{31,32,33,34,35,0}},{1,2,{46,47,48,49,50,0}}},
    {{2,1,{61,62,63,64,65,66}},{2,2,{76,77,78,79,80,81}}},
    {{3,1,{91,92,93,94,95,96}},{3,2,{106,107,108,109,110,111}}}};
constexpr uint8_t JobOf(uint8_t school){return uint8_t(school/4);}
constexpr uint8_t GroupOf(uint8_t school){return uint8_t((school/2)%2+1);}
// Supports of a school act on the skills of that school's subclass.
inline bool SkillOfSchool(uint8_t school,uint32_t skill){
    if(school>=SchoolCount)return false;
    const auto& s=Skills[JobOf(school)][GroupOf(school)-1];
    for(auto v:s.skills)if(v && v==skill)return true;
    return false;
}
constexpr Kind KindOf(uint8_t school){return school>=10?Kind::Magic:Kind::Physical;}

// --- Supports (plan §3 roles; same contract for all 16 schools) -------------------------
struct Supports {int32_t damageBps=0,spBps=0,cooldownBps=0,radiusBps=0;uint8_t extraTargets=0;};
inline Supports SupportsFor(const Build& b,uint32_t skill){
    Supports out;
    for(uint8_t school=0;school<SchoolCount;++school){
        if(!SkillOfSchool(school,skill))continue;
        if(b.Has(school,Focus))out.damageBps+=Lerp(800,1500,b.Feed(school,Focus));
        if(b.Has(school,Flow))out.spBps+=Lerp(1500,3000,b.Feed(school,Flow));
        if(b.Has(school,Momentum))out.cooldownBps+=Lerp(1000,2000,b.Feed(school,Momentum));
        if(b.Has(school,Horizon)){out.radiusBps+=Lerp(1000,2000,b.Feed(school,Horizon));out.extraTargets=uint8_t(out.extraTargets+(b.Feed(school,Horizon)>=3?2:1));}
    }
    // Floors: SP cost never below 50%, cooldown never below 60%.
    if(out.spBps>5000)out.spBps=5000;
    if(out.cooldownBps>4000)out.cooldownBps=4000;
    return out;
}
// Siper: damage taken reduction from every worn Bulwark, total cap 10%.
inline int32_t BulwarkBps(const Build& b){
    int32_t sum=0;
    for(uint8_t s=0;s<SchoolCount;++s)if(b.Has(s,Bulwark))sum+=Lerp(400,800,b.Feed(s,Bulwark));
    return sum>1000?1000:sum;
}
// Cooldown and SP: computed integers only; the shared CSkillProto is never touched.
constexpr int32_t ApplyReduction(int32_t value,int32_t bps,int32_t floor=0){
    const int32_t r=value-Scale(value,bps);
    return r<floor?floor:r;
}
constexpr uint32_t MinCooldownMs=1000;

// --- Core parameters (catalog-v2.json, K13; plan §3 for schools 6..15) ---------------------
struct Range {int32_t lo,hi;};            // main effect bps range, scaled by core feed
constexpr Range CoreDamage[SchoolCount]={
    {1500,2200},  // 0 Tempo: timed wave bonus
    {7000,9000},  // 1 Wind ring outgoing (return = -2000)
    {4000,5500},  // 2 Fault line wave
    {8000,12000}, // 3 Iron Guard: DEF x 0.8-1.2 per stack
    {2500,3500},  // 4 Pincer bonus
    {12000,16000},// 5 Toxin K+C explosion
    {5000,5000},  // 6 Hunter: pierce 50% (extra arrows use normal damage)
    {4500,6500},  // 7 Trap trigger (sim: traps already multiply per cast)
    {4000,6000},  // 8 Phantom copy
    {1200,1800},  // 9 Debt repayment of recorded damage (sim-tuned from 20-30%)
    {1000,1500},  // 10 Ember ring tick (sim-tuned from 20-30%; explosion 150-220%)
    {2000,3000},  // 11 Orbit spirit hit (sim-tuned from 35-50%)
    {2500,3500},  // 12 Ember stack burst
    {4000,5000},  // 13 Charm field tick (sim-tuned from 25-35%)
    {8000,12000}, // 14 Overload explosion
    {300,500}};   // 15 Current charge from linked allies' damage
// Effects the catalog defines as "% of the skill hit" scale from the trigger skill's typical
// damage (multiple of the attack grade), not from the attack grade itself (tools/emblem_sim.py).
constexpr int32_t SkillScale[SchoolCount]={40000,10000,33000,10000,30000,24000,10000,10000,30000,10000,10000,10000,24000,10000,20000,10000};
constexpr int32_t HunterArrowBps=4000;   // extra arrow per Odak (sim-tuned from 25%)
constexpr uint8_t BaseCap[SchoolCount]={5,1,1,10,1,3,6,6,2,8,2,3,5,6,4,4};

// --- Tempo (0): timing windows between the three waves --------------------------------------
constexpr uint32_t TempoWindowMs=250;
constexpr uint32_t TempoWindowStart[3]={300,650,1000}; // ms after the cast
// Returns the wave index (0..2) whose window contains elapsed, or -1.
constexpr int TempoWave(uint32_t elapsed){
    for(int i=0;i<3;++i)if(elapsed>=TempoWindowStart[i] && elapsed<TempoWindowStart[i]+TempoWindowMs)return i;
    return -1;
}

// --- Geometry -------------------------------------------------------------------------
struct Point {double x=0,y=0;};
inline double Dist2(Point a,Point b){return (a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y);}
inline double SegmentDist(Point p,Point a,Point b){
    const double dx=b.x-a.x,dy=b.y-a.y,len2=dx*dx+dy*dy;
    double t=len2>0?((p.x-a.x)*dx+(p.y-a.y)*dy)/len2:0;
    t=t<0?0:t>1?1:t;
    return std::sqrt(Dist2(p,{a.x+t*dx,a.y+t*dy}));
}
// Segment intersection point (6-piece Fault Line).
inline bool Intersect(Point a,Point b,Point c,Point d,Point& out){
    const double r1=b.x-a.x,r2=b.y-a.y,s1=d.x-c.x,s2=d.y-c.y,den=r1*s2-r2*s1;
    if(std::fabs(den)<1e-9)return false;
    const double t=((c.x-a.x)*s2-(c.y-a.y)*s1)/den,u=((c.x-a.x)*r2-(c.y-a.y)*r1)/den;
    if(t<0||t>1||u<0||u>1)return false;
    out={a.x+t*r1,a.y+t*r2};return true;
}
// Angle in degrees between the directions from target to attacker A and to attacker B.
inline double SeparationDeg(Point target,Point a,Point b){
    const double ax=a.x-target.x,ay=a.y-target.y,bx=b.x-target.x,by=b.y-target.y;
    const double la=std::sqrt(ax*ax+ay*ay),lb=std::sqrt(bx*bx+by*by);
    if(la<1||lb<1)return 0;
    double c=(ax*bx+ay*by)/(la*lb);c=c>1?1:c<-1?-1:c;
    return std::acos(c)*180.0/3.14159265358979323846;
}
// Cone test: point inside a cone of halfAngle around rotation (degrees, Metin2 0 = +y, clockwise).
inline Point Forward(double rotationDeg,double length,Point origin){
    const double r=rotationDeg*3.14159265358979323846/180.0;
    return {origin.x+std::sin(r)*length,origin.y+std::cos(r)*length};
}
inline bool InCone(Point origin,double rotationDeg,double halfAngleDeg,double range,Point p){
    if(Dist2(origin,p)>range*range)return false;
    const Point f=Forward(rotationDeg,100,origin);
    return SeparationDeg(origin,f,p)<=halfAngleDeg;
}
inline double Cross(Point o,Point a,Point b){return (a.x-o.x)*(b.y-o.y)-(a.y-o.y)*(b.x-o.x);}
inline bool InTriangle(Point p,Point a,Point b,Point c){
    const double d1=Cross(p,a,b),d2=Cross(p,b,c),d3=Cross(p,c,a);
    const bool neg=d1<0||d2<0||d3<0,pos=d1>0||d2>0||d3>0;
    return !(neg&&pos);
}

// --- Companion roles (K11): one slot, needs a summoned pet; no stat or EXP multiplier ----------
enum CompanionRole:int8_t {Collector=0,Explorer=1,Guardian=2,Hunter=3};
constexpr uint32_t GuardianIntervalMs=10000,HunterIntervalMs=2000;
constexpr int32_t GuardianShieldBps(uint8_t feed){return Lerp(200,400,feed);}   // of max HP, every 10 s
constexpr int32_t HunterDamageBps(uint8_t feed){return Lerp(1500,2500,feed);}   // of the attack grade, every 2 s
constexpr int32_t CollectorLootRange(uint8_t feed){return 3000+Lerp(1000,2000,feed);} // base looting range 3000
constexpr int32_t BaseLootRange=3000;
constexpr uint32_t ExplorerIntervalMs=30000;
constexpr int32_t ExplorerRange=9000;                // about one sector ring around the owner
// 8-way compass from the owner to a point (Metin2 map y grows southwards).
inline const char* Compass(double dx,double dy){
    static const char* names[8]={"kuzey","kuzeydogu","dogu","guneydogu","guney","guneybati","bati","kuzeybati"};
    const double a=std::atan2(dx,-dy)*180.0/3.14159265358979323846;
    const int i=int(((a<0?a+360.0:a)+22.5)/45.0)%8;
    return names[i];
}
// Saat (K9-7): a stage cleared within its time limit gives the grace during the next stage's first 20 s.
constexpr uint32_t HourDelayMs=1500,HourWindowMs=20000;
constexpr bool HourInTime(uint32_t elapsedSec,uint32_t limitSec){return limitSec>0 && elapsedSec<=limitSec;}

// --- Oaths (K9) ------------------------------------------------------------------------
enum Oath:uint8_t {Harmony=0,Measure,Road,Insight,Kinship,ShieldBond,Hour,Patience,SingleBreath,Vanguard,Flawless};
constexpr uint32_t PenitenceMs=5000,SingleBreathPenitenceMs=60000;
struct OathValue {int32_t lo,hi;};
constexpr OathValue OathGrace[OathCount]={
    {200,300},   // Harmony: skill damage per stack (max 4)
    {600,1000},  // Measure: cooldown reduction while SP 40-70%
    {600,900},   // Road: engine radius per step (max 3)
    {400,700},   // Insight: boss damage per stack (max 3, 8 s)
    {1000,1500}, // Kinship: share of crit chance to nearest member
    {300,500},   // Shield Bond: defence per 5% max HP taken (cap 15%)
    {500,800},   // Hour: damage in the first 20 s of the next stage
    {1500,2500}, // Patience: next skill damage
    {800,1200},  // Single Breath: all damage
    {800,1200},  // Vanguard: damage taken reduction
    {1500,2500}};// Flawless: critical damage
// Harmony: a different skill than the previous one adds a stack; repeating breaks the oath.
struct HarmonyState {uint32_t lastSkill=0;uint8_t stacks=0;uint32_t brokenUntil=0;};
inline void HarmonyCast(HarmonyState& s,uint32_t skill,uint32_t now){
    if(s.lastSkill && s.lastSkill==skill){s.stacks=0;s.brokenUntil=now+PenitenceMs;}
    else if(int32_t(now-s.brokenUntil)>=0 && s.stacks<4)++s.stacks;
    s.lastSkill=skill;
}
constexpr bool MeasureKept(int64_t sp,int64_t maxSp){return maxSp>0 && sp*100>=maxSp*40 && sp*100<=maxSp*70;}
// Patience: 3 s without skills while landing normal hits; internal cooldown 3 s.
struct PatienceState {uint32_t lastSkill=0;bool hitSince=false;uint32_t lastProc=0;};
inline bool PatienceReady(const PatienceState& s,uint32_t now){
    return s.hitSince && now-s.lastSkill>=3000 && (s.lastProc==0 || now-s.lastProc>=3000);
}
// Single Breath: grace while no potion was used in the last 60 s.
constexpr bool SingleBreathKept(uint32_t lastPotion,bool everUsed,uint32_t now){return !everUsed || now-lastPotion>=SingleBreathPenitenceMs;}
// Flawless: 30 s without taking damage.
constexpr bool FlawlessKept(uint32_t lastHitTaken,bool everHit,uint32_t now,uint32_t equippedAt){
    return now-(everHit?lastHitTaken:equippedAt)>=30000;
}
}
