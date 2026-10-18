// C4.1 event calendar wire layout and schedule rules (common/event_calendar.h).
#include "common/event_calendar.h"
#include "common/ox_quiz.h"
#include "common/gathering.h"
#include "common/titles.h"
#include "common/party_loot.h"
#include "common/lfg.h"
#include "common/wardrobe.h"
#include "common/wave_defense.h"
#include "common/telegraph.h"
#include "common/ancient_portals.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
using namespace EventCalendar;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)

static Entry Make(uint8_t weekday,uint16_t start,uint16_t end,uint8_t kind,uint16_t value){
    Entry e{};e.id=1;e.weekday=weekday;e.startMin=start;e.endMin=end;e.kind=kind;e.value=value;
    CopyTitle(e.titleTr,"Deneme");CopyTitle(e.titleEn,"Test");return e;
}

int main(){
    CHECK(sizeof(Entry)==106 && sizeof(CGRequest)==8 && sizeof(GCHead)==25);
    CHECK(CGHeader==0x0D20 && GCHeader==0x0D21);

    // Entry bounds: weekday 0..6, start < end <= 24:00, a known kind, value 1..300.
    CHECK(ValidEntry(Make(0,0,1440,Exp,1)) && ValidEntry(Make(6,1200,1320,Gold,MaxValue)));
    CHECK(!ValidEntry(Make(7,0,60,Exp,10)) && !ValidEntry(Make(0,60,60,Exp,10)) && !ValidEntry(Make(0,60,1441,Exp,10)));
    CHECK(!ValidEntry(Make(0,0,60,None,10)) && !ValidEntry(Make(0,0,60,KindCount,10)));
    CHECK(!ValidEntry(Make(0,0,60,Drop,0)) && !ValidEntry(Make(0,0,60,Drop,MaxValue+1)));

    // Overlap: same kind and day with intersecting windows only; touching windows do not overlap.
    CHECK(Overlaps(Make(2,600,720,Exp,10),Make(2,700,800,Exp,20)));
    CHECK(!Overlaps(Make(2,600,720,Exp,10),Make(2,720,800,Exp,20)));
    CHECK(!Overlaps(Make(2,600,720,Exp,10),Make(2,600,720,Drop,20)));
    CHECK(!Overlaps(Make(2,600,720,Exp,10),Make(3,600,720,Exp,20)));

    // Remaining time is measured to the end of the window, never before start or at the end.
    const Entry e=Make(4,1200,1380,Exp,25);       // Friday 20:00-23:00
    CHECK(RemainingSec(e,4,1199,59)==0);
    CHECK(RemainingSec(e,4,1200,0)==180u*60u);
    CHECK(RemainingSec(e,4,1379,30)==30);
    CHECK(RemainingSec(e,4,1380,0)==0 && RemainingSec(e,3,1250,0)==0);

    // struct tm counts weekdays from Sunday; the schedule counts from Monday.
    CHECK(WeekdayFromTm(1)==0 && WeekdayFromTm(0)==6 && WeekdayFromTm(6)==5);

    // A received head must match its own length and entry count exactly.
    GCHead h{};h.count=2;h.length=uint16_t(sizeof(GCHead)+2*sizeof(Entry));
    CHECK(ValidHead(h,sizeof(GCHead)+2*sizeof(Entry)));
    CHECK(!ValidHead(h,sizeof(GCHead)+sizeof(Entry)));
    h.count=MaxEntries+1;h.length=uint16_t(sizeof(GCHead)+h.count*sizeof(Entry));
    CHECK(!ValidHead(h,h.length));

    // Titles are always terminated, even when the source is too long.
    Entry t{};CopyTitle(t.titleTr,"0123456789012345678901234567890123456789012345678901234567890");
    CHECK(t.titleTr[TitleLen-1]==0);

    // C4.2 OX quiz HUD and rules.
    CHECK(sizeof(OxQuiz::State)==172 && OxQuiz::GCHeader==0x0D22);
    CHECK(ValidEntry(Make(5,1260,1290,Ox,120)));
    CHECK(OxQuiz::LevelForRound(1)==1 && OxQuiz::LevelForRound(5)==1 && OxQuiz::LevelForRound(6)==2);
    CHECK(OxQuiz::LevelForRound(10)==2 && OxQuiz::LevelForRound(11)==3 && OxQuiz::LevelForRound(15)==3);
    // Winner payouts never push gold over the cap.
    CHECK(OxQuiz::PayableYang(0,250000,2000000000)==250000);
    CHECK(OxQuiz::PayableYang(1999900000,250000,2000000000)==100000);
    CHECK(OxQuiz::PayableYang(2000000000,250000,2000000000)==0);
    OxQuiz::State st{};CHECK(OxQuiz::Valid(st));
    st.phase=OxQuiz::Cancelled+1;CHECK(!OxQuiz::Valid(st));
    st.phase=OxQuiz::Question;st.answer=OxQuiz::X+1;CHECK(!OxQuiz::Valid(st));
    st.answer=OxQuiz::O;st.round=OxQuiz::MaxRounds+1;CHECK(!OxQuiz::Valid(st));

    // C4.3 gathering: the HUD and the server share one pull-time table and one rounding rule.
    CHECK(sizeof(Gathering::Hook)==24 && sizeof(Gathering::Strike)==8 && Gathering::GCHeader==0x0D23 && Gathering::CGHeader==0x0D24);
    for(uint32_t ms=0;ms<=7000;ms+=37){
        const int old=int((ms+99)/200)>30?30:int((ms+99)/200);   // fishing::Compute before the move
        CHECK(int(Gathering::StepFor(ms))==old);
    }
    CHECK(Gathering::FishingTime[0][15]==80 && Gathering::FishingTime[3][0]==100 && Gathering::FishingTime[2][5]==80);
    CHECK(Gathering::InStrike(1000,1000,700) && Gathering::InStrike(1699,1000,700));
    CHECK(!Gathering::InStrike(999,1000,700) && !Gathering::InStrike(1700,1000,700));
    CHECK(Gathering::MiningChance(40,true)==55 && Gathering::MiningChance(95,true)==100 && Gathering::MiningChance(40,false)==40);
    Gathering::Hook fh{};fh.kind=Gathering::Fishing;fh.timeType=2;fh.windowMs=Gathering::FishingWindowMs;CHECK(Gathering::ValidHook(fh));
    fh.timeType=Gathering::TimeTypes;CHECK(!Gathering::ValidHook(fh));
    fh.timeType=Gathering::NoFishType;CHECK(Gathering::ValidHook(fh));
    Gathering::Hook mh{};mh.kind=Gathering::Mining;mh.sequence=7;mh.windowMs=10000;mh.strikeStartMs=5000;mh.strikeLenMs=700;CHECK(Gathering::ValidHook(mh));
    mh.strikeStartMs=9500;CHECK(!Gathering::ValidHook(mh));
    mh.strikeStartMs=5000;mh.sequence=0;CHECK(!Gathering::ValidHook(mh));

    // D2.1 titles: shared table and request rules.
    CHECK(Title::ValidTable() && Title::Count==13 && Title::Find(12) && !Title::Find(0) && !Title::Find(14));
    CHECK(Title::Find(1)->achievement==1 && Achievement::Table[1].target==10000);   // Avcı = 10 000 monsters
    CHECK(Title::Find(12)->flag && Title::Find(12)->achievement==Title::NoAchievement);   // Bilge comes from the OX event
    Title::Request tr{};tr.sequence=1;CHECK(Title::Valid(tr));
    tr.title=3;CHECK(!Title::Valid(tr));                 // a list request carries no title
    tr.action=Title::Select;CHECK(Title::Valid(tr));
    tr.title=0;CHECK(Title::Valid(tr));                  // selecting 0 hides the title
    tr.title=99;CHECK(!Title::Valid(tr));
    tr.title=3;tr.sequence=0;CHECK(!Title::Valid(tr));

    // D2.3 party loot rule.
    CHECK(sizeof(PartyLoot::Request)==5 && sizeof(PartyLoot::State)==5 && PartyLoot::CGHeader==0x0D28);
    CHECK(PartyLoot::ValidMode(PartyLoot::RoundRobin) && PartyLoot::ValidMode(PartyLoot::Random) && !PartyLoot::ValidMode(3));
    CHECK(PartyLoot::RandomPick(0,0)==-1 && PartyLoot::RandomPick(3,2)==2 && PartyLoot::RandomPick(3,9)==2 && PartyLoot::RandomPick(3,-1)==0);

    // D2.2 group finder.
    CHECK(sizeof(Lfg::Request)==53 && sizeof(Lfg::Entry)==76 && sizeof(Lfg::Applicant)==32 && sizeof(Lfg::Head)==12);
    CHECK(Lfg::JobAllowed(0,3) && Lfg::JobAllowed(0x02,1) && !Lfg::JobAllowed(0x02,0) && !Lfg::JobAllowed(0x0F,4));
    Lfg::Request lr{};lr.sequence=5;CHECK(Lfg::Valid(lr));
    lr.action=Lfg::Create;lr.goal=Lfg::GoalCount;CHECK(!Lfg::Valid(lr));
    lr.goal=Lfg::Tower;lr.classes=0x10;CHECK(!Lfg::Valid(lr));
    lr.classes=0x05;lr.minLevel=0;CHECK(!Lfg::Valid(lr));
    lr.minLevel=75;CHECK(Lfg::Valid(lr));
    memset(lr.note,'a',sizeof(lr.note));CHECK(!Lfg::Valid(lr));              // unterminated note
    lr.note[Lfg::NoteLen-1]=0;CHECK(Lfg::Valid(lr));
    lr.action=Lfg::Apply;lr.listing=0;CHECK(!Lfg::Valid(lr));
    lr.action=Lfg::Accept;lr.applicant=0;CHECK(!Lfg::Valid(lr));
    lr.action=7;CHECK(!Lfg::Valid(lr));
    Lfg::Head lh{};lh.count=2;lh.applicants=1;
    const size_t lt=sizeof(Lfg::Head)+2*sizeof(Lfg::Entry)+sizeof(Lfg::Applicant);lh.length=uint16_t(lt);
    CHECK(Lfg::ValidHead(lh,lt) && !Lfg::ValidHead(lh,lt-1));
    lh.applicants=Lfg::MaxApplicants+1;CHECK(!Lfg::ValidHead(lh,lt));

    // D5.1 wardrobe.
    CHECK(sizeof(Wardrobe::Request)==14 && sizeof(Wardrobe::Head)==20 && Wardrobe::CGHeader==0x0D2C);
    CHECK(Wardrobe::LookOf(11209)==11200 && Wardrobe::LookOf(11200)==11200 && Wardrobe::LookOf(19)==10);
    Wardrobe::Request wr{};wr.sequence=1;CHECK(Wardrobe::Valid(wr));
    wr.action=Wardrobe::Apply;CHECK(!Wardrobe::Valid(wr));            // apply needs a look
    wr.vnum=11205;CHECK(!Wardrobe::Valid(wr));                        // and the chain's +0 vnum
    wr.vnum=11200;CHECK(Wardrobe::Valid(wr));
    wr.slot=Wardrobe::SlotCount;CHECK(!Wardrobe::Valid(wr));
    wr.slot=Wardrobe::Body;wr.action=Wardrobe::Clear;CHECK(!Wardrobe::Valid(wr));
    wr.vnum=0;CHECK(Wardrobe::Valid(wr));
    CHECK(Wardrobe::ValidHead(2,uint16_t(sizeof(Wardrobe::Head)+8),sizeof(Wardrobe::Head)+8));
    CHECK(!Wardrobe::ValidHead(Wardrobe::MaxLooks+1,0,sizeof(Wardrobe::Head)+4*(Wardrobe::MaxLooks+1)));

    // C3 seal defense.
    CHECK(sizeof(WaveDefense::Request)==9 && sizeof(WaveDefense::State)==18 && WaveDefense::GCHeader==0x0D2F);
    CHECK(WaveDefense::BandFor(1)==0 && WaveDefense::BandFor(15)==0 && WaveDefense::BandFor(16)==1 && WaveDefense::BandFor(300)==6);
    CHECK(WaveDefense::DifficultyFor(105)==1 && WaveDefense::DifficultyFor(106)==2 && WaveDefense::DifficultyFor(201)==3);
    CHECK(WaveDefense::PawnsFor(1)==5 && WaveDefense::PawnsFor(10)==10 && WaveDefense::PawnsFor(20)==15);
    CHECK(!WaveDefense::BossWave(0) && WaveDefense::BossWave(5) && !WaveDefense::BossWave(6) && WaveDefense::BossWave(20));
    CHECK(WaveDefense::Drain(0)==0 && WaveDefense::Drain(10)==40);
    // An unattended 10-monster wave takes 16 % of the seal in its 40 seconds.
    CHECK(WaveDefense::Drain(10)*WaveDefense::WaveSeconds==1600);
    CHECK(WaveDefense::RewardYang(4)==0 && WaveDefense::RewardDust(5)==10 && WaveDefense::RewardYang(20)==600000);
    for(const auto& b:WaveDefense::Bands){CHECK(b.boss!=0);for(uint32_t v:b.pawns)CHECK(v!=0);}
    WaveDefense::Request wq{};wq.sequence=3;CHECK(WaveDefense::Valid(wq));
    wq.action=2;CHECK(!WaveDefense::Valid(wq));
    WaveDefense::State ws{};CHECK(WaveDefense::ValidState(ws));
    ws.seal=WaveDefense::SealMax+1;CHECK(!WaveDefense::ValidState(ws));

    // B2 day/night and B4 telegraph.
    CHECK(IsNight(21*60) && IsNight(0) && IsNight(5*60+59) && !IsNight(6*60) && !IsNight(20*60+59));
    CHECK(sizeof(Telegraph::Warning)==20 && Telegraph::GCHeader==0x0D30);
    CHECK(!Telegraph::Worth(299) && Telegraph::Worth(300) && !Telegraph::Worth(10001));
    CHECK(Telegraph::RadiusFor(0)==300 && Telegraph::RadiusFor(5000)==3000 && Telegraph::RadiusFor(450)==450);
    Telegraph::Warning tw{};tw.radius=300;tw.delayMs=800;CHECK(Telegraph::Valid(tw));
    tw.delayMs=100;CHECK(!Telegraph::Valid(tw));

    // C2 ancient portals.
    {
        using namespace AncientPortals;
        CHECK(sizeof(Request)==11 && sizeof(Info)==17 && RegionCount==5);
        for(int w=0;w<20;++w){
            CHECK(WeeklyMutator(w,0)!=WeeklyMutator(w,1));
            CHECK(LimitFor(w)>=BaseLimitSec*3/4 && LimitFor(w)<=BaseLimitSec*13/10);
            for(uint8_t t=1;t<=MaxTier;++t){
                CHECK(DifficultyFor(t,w)>=1 && DifficultyFor(t,w)<=3);
                CHECK(MonstersFor(t,w)>=40+6*t);
                // The payer's reward stays within twice the Yang cost, even with Bereket.
                CHECK(RewardYang(t,w)<=CostYang(t)*2 && RewardYang(t,w)>=CostYang(t));
            }
        }
        CHECK(DifficultyFor(1,0)>=1 && DifficultyFor(8,1)==3);
        Request pr{};pr.sequence=1;CHECK(Valid(pr));
        pr.action=Start;pr.region=RegionCount;CHECK(!Valid(pr));
        pr.region=0;pr.tier=0;CHECK(!Valid(pr));
        pr.tier=MaxTier;CHECK(Valid(pr));
        pr.tier=MaxTier+1;CHECK(!Valid(pr));
        for(const auto& r:Regions){CHECK(r.boss!=0 && r.minLevel>0);for(uint32_t v:r.pawns)CHECK(v!=0);}
    }

    std::puts("event calendar: wire layout, entry bounds, overlap, remaining time, weekday mapping, head validation, OX HUD and payout cap, gathering timing, titles, party loot, group finder, wardrobe, seal defense, day/night, telegraph, ancient portals passed");
    return 0;
}
