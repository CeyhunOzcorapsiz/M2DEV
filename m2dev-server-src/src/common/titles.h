#pragma once
#include <cstdint>
#include "achievements.h"
// D2.1 Unvanlar: titles shown above the name to everyone nearby. The server owns the list:
// a title is earned by reaching an achievement (counters kept by the server) or by a server
// event that sets its flag (OX winner, last season tier). Titles give no power.
namespace Title {
#ifdef ENABLE_TITLES
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0D25,GCListHeader=0x0D26,GCTagHeader=0x0D27;
constexpr uint8_t NoAchievement=0xFF;
struct Def {uint8_t id;uint8_t achievement;const char* flag;const char* nameTr;const char* nameEn;uint32_t color;};
// id 0 means "no title". Achievement indexes refer to Achievement::Table.
constexpr Def Table[]={
    {1,1,nullptr,"Avcı","Hunter",0xFFB8E986},
    {2,2,nullptr,"Usta Avcı","Master Hunter",0xFF7BD88F},
    {3,4,nullptr,"Patron Avcısı","Boss Hunter",0xFFFF8A65},
    {4,8,nullptr,"Metin Yıkıcı","Stone Breaker",0xFFB0BEC5},
    {5,10,nullptr,"Zindan Gezgini","Dungeon Walker",0xFF64B5F6},
    {6,11,nullptr,"Zindan Efsanesi","Dungeon Legend",0xFF42A5F5},
    {7,13,nullptr,"Mühür Bilgini","Seal Scholar",0xFFBA68C8},
    {8,15,nullptr,"Damgacı","Engraver",0xFF9575CD},
    {9,17,nullptr,"Demirci","Smith",0xFFFFB74D},
    {10,19,nullptr,"Sözleşmeci","Contractor",0xFF4DB6AC},
    {11,22,nullptr,"Hatıra Bekçisi","Keeper of Memories",0xFFF06292},
    {12,NoAchievement,"title.ox","Bilge","Sage",0xFFFFD54F},
    {13,NoAchievement,"title.season1","Kor Sezonu Gezgini","Ember Season Wanderer",0xFFFF7043},
};
constexpr uint8_t Count=sizeof(Table)/sizeof(Table[0]);
static_assert(Count<=31,"owned mask is 32 bits with bit 0 unused");
constexpr const Def* Find(uint8_t id){for(const auto& d:Table)if(d.id==id)return &d;return nullptr;}
constexpr bool ValidTable(){
    for(uint8_t i=0;i<Count;++i){
        if(Table[i].id!=i+1)return false;
        if(Table[i].achievement!=NoAchievement && Table[i].achievement>=Achievement::Count)return false;
        if((Table[i].achievement==NoAchievement)==(Table[i].flag==nullptr))return false;
    }
    return true;
}
static_assert(ValidTable(),"title table: ids 1..n in order, exactly one source each");
enum Action:uint8_t {List=1,Select=2};
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=List,title=0;};
struct ListResult {uint16_t header=GCListHeader,length=sizeof(ListResult);uint32_t sequence=0;uint32_t owned=0;uint8_t selected=0;};
struct Tag {uint16_t header=GCTagHeader,length=sizeof(Tag);uint32_t vid=0;uint8_t title=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==10 && sizeof(ListResult)==13 && sizeof(Tag)==9,"Title wire layout");
inline bool Valid(const Request& r){
    return r.header==CGHeader && r.length==sizeof(r) && r.sequence
        && (r.action==List ? r.title==0 : r.action==Select && (r.title==0 || Find(r.title)));
}
}
