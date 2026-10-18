#pragma once
#include <cstdint>
#include <cstring>
// D2.2 Grup Bulucu: listings live on the game core (the channel), are cleared when the leader
// leaves or after 30 minutes, and joining always goes through the normal party invite, so all
// existing party rules (empire, level range, dungeon, block mode) still apply.
namespace Lfg {
#ifdef ENABLE_LFG
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0D2A,GCHeader=0x0D2B;
constexpr uint8_t MaxListings=48,MaxApplicants=8,NoteLen=32,NameLen=25,PartyMax=8;
constexpr uint32_t ListingSeconds=30*60,RequestCooldownMs=400;
// Goals are content that exists on this server (the five K25 dungeons, metin and free hunting).
enum Goal:uint8_t {FreeHunt=0,Monkey=1,Fire=2,Snow=3,Catacomb=4,Tower=5,MetinHunt=6,GoalCount=7};
constexpr const char* GoalNamesTr[GoalCount]={"Serbest av","Maymun Zindanı","Alev Zindanı","Kar Zindanı","Şeytan Katakombu","Şeytan Kulesi","Metin avı"};
constexpr uint8_t ClassMask=0x0F;   // bit per job: warrior, ninja, sura, shaman; 0 = anyone
enum Action:uint8_t {List=1,Create=2,Remove=3,Apply=4,Accept=5,Decline=6};
enum Status:uint8_t {Ok=0,Invalid,Busy,NotFound,Full,LevelTooLow,WrongClass,AlreadyListed,NotLeader,InParty,AlreadyApplied,TooManyApplicants,ListingsFull};
#pragma pack(push,1)
struct Request {
    uint16_t header=CGHeader,length=sizeof(Request);
    uint32_t sequence=0;
    uint8_t action=List,goal=FreeHunt,classes=0;
    uint16_t minLevel=1;
    uint32_t listing=0,applicant=0;
    char note[NoteLen]{};
};
struct Entry {
    uint32_t id=0,leaderPid=0;
    char leaderName[NameLen]{};
    uint16_t leaderLevel=0,minLevel=1;
    uint8_t goal=FreeHunt,classes=0,members=1,applied=0,mine=0;
    uint16_t minutesLeft=0;
    char note[NoteLen]{};
};
struct Applicant {uint32_t pid=0;char name[NameLen]{};uint16_t level=0;uint8_t job=0;};
struct Head {
    uint16_t header=GCHeader,length=sizeof(Head);
    uint32_t sequence=0;
    uint8_t action=List,status=Ok,count=0,applicants=0;   // followed by Entry[count], Applicant[applicants]
};
#pragma pack(pop)
static_assert(sizeof(Request)==53 && sizeof(Entry)==76 && sizeof(Applicant)==32 && sizeof(Head)==12,"LFG wire layout");

constexpr bool JobAllowed(uint8_t classes,uint8_t job){return classes==0 || (job<4 && (classes&(1u<<job)));}
inline bool Terminated(const char* text,size_t len){return std::memchr(text,0,len)!=nullptr;}
inline bool Valid(const Request& r){
    if(r.header!=CGHeader || r.length!=sizeof(r) || !r.sequence || r.action<List || r.action>Decline)return false;
    if(!Terminated(r.note,NoteLen))return false;
    switch(r.action){
        case Create:return r.goal<GoalCount && (r.classes&~ClassMask)==0 && r.minLevel>=1 && r.minLevel<=300;
        case Apply:return r.listing!=0;
        case Accept:case Decline:return r.applicant!=0;
        default:return true;
    }
}
constexpr bool ValidHead(const Head& h,size_t total){
    return h.header==GCHeader && h.count<=MaxListings && h.applicants<=MaxApplicants && h.length==total
        && total==sizeof(Head)+size_t(h.count)*sizeof(Entry)+size_t(h.applicants)*sizeof(Applicant);
}
}
