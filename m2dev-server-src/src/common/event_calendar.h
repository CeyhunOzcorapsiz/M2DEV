#pragma once
#include <cstdint>
#include <cstring>
// C4.1 Etkinlik Takvimi: a weekly schedule (share/conf/event_calendar.txt) of server-wide bonuses.
// The scheduler core grants each running entry as an all-empire priv (exp / item drop / gold drop)
// that expires by itself at the entry's end, so the bonus is real, persisted by the db core and
// shared by every channel. Clients only ask for the schedule and the bonuses in force right now.
namespace EventCalendar {
#ifdef ENABLE_EVENT_CALENDAR
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0D20,GCHeader=0x0D21;
constexpr uint8_t MaxEntries=32;
constexpr size_t TitleLen=48;
constexpr uint16_t MinutesPerDay=24*60;
constexpr uint16_t MaxValue=300;            // +300 % at most; the priv system itself caps at 1000
enum Kind:uint8_t {None=0,Exp=1,Drop=2,Gold=3,Ox=4,KindCount=5};   // Ox value: max participants

#pragma pack(push,1)
struct Entry {
    uint16_t id=0;
    uint8_t weekday=0;                      // 0 Monday .. 6 Sunday, server local time
    uint16_t startMin=0,endMin=0;           // [start, end) minutes of that day
    uint8_t kind=None;
    uint16_t value=0;                       // bonus percent
    char titleTr[TitleLen]{};
    char titleEn[TitleLen]{};
};
struct CGRequest {uint16_t header=CGHeader,length=sizeof(CGRequest);uint32_t sequence=0;};
struct GCHead {
    uint16_t header=GCHeader,length=sizeof(GCHead);
    uint32_t sequence=0;
    int64_t serverTime=0;                   // unix seconds
    int16_t utcOffsetMin=0;                 // server local time = UTC + offset
    uint16_t activeExp=0,activeDrop=0,activeGold=0; // bonuses in force for the asking character
    uint8_t count=0;                        // followed by count Entry records
};
#pragma pack(pop)
static_assert(sizeof(Entry)==106,"Event calendar entry wire layout");
static_assert(sizeof(CGRequest)==8,"Event calendar request wire layout");
static_assert(sizeof(GCHead)==25,"Event calendar head wire layout");

constexpr bool ValidKind(uint8_t k){return k>=Exp && k<KindCount;}
constexpr bool ValidEntry(const Entry& e){
    return e.weekday<7 && e.startMin<e.endMin && e.endMin<=MinutesPerDay && ValidKind(e.kind)
        && e.value>0 && e.value<=MaxValue;
}
constexpr bool Overlaps(const Entry& a,const Entry& b){
    return a.kind==b.kind && a.weekday==b.weekday && a.startMin<b.endMin && b.startMin<a.endMin;
}
// Seconds the entry still runs at (weekday, minute, second); 0 when it is not running.
constexpr uint32_t RemainingSec(const Entry& e,uint8_t weekday,uint16_t minute,uint8_t second){
    if(weekday!=e.weekday || minute<e.startMin || minute>=e.endMin)return 0;
    return uint32_t(e.endMin-minute)*60u-second;
}
// B2 day/night: night from 21:00 to 05:59 server time (the "day" event flag, 1 = night).
constexpr uint16_t NightStartMin=21*60,NightEndMin=6*60;
constexpr bool IsNight(uint16_t minute){return minute>=NightStartMin || minute<NightEndMin;}
// struct tm::tm_wday is 0 for Sunday; the schedule counts from Monday.
constexpr uint8_t WeekdayFromTm(int tmWday){return uint8_t((tmWday+6)%7);}
constexpr bool ValidHead(const GCHead& h,size_t total){
    return h.header==GCHeader && h.count<=MaxEntries && total==sizeof(GCHead)+size_t(h.count)*sizeof(Entry)
        && h.length==total;
}
inline void CopyTitle(char (&dst)[TitleLen],const char* src){
    std::memset(dst,0,TitleLen);
    if(src)std::strncpy(dst,src,TitleLen-1);
}
}
