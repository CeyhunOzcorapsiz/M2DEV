// C4.1 event calendar wire layout and schedule rules (common/event_calendar.h).
#include "common/event_calendar.h"
#include "common/ox_quiz.h"
#include <cstdio>
#include <cstdlib>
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

    std::puts("event calendar: wire layout, entry bounds, overlap, remaining time, weekday mapping, head validation, OX HUD and payout cap passed");
    return 0;
}
