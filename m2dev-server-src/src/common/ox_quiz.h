#pragma once
#include <cstdint>
#include <cstring>
// C4.2 Bilgi Yarışması: the calendar starts the classic OX event on map 113 and the server runs it
// (join window, questions, judging by where each player stands, rewards). Clients only receive
// this state for their HUD; answering is still done by walking to the O (east) or X (west) side.
namespace OxQuiz {
constexpr uint16_t GCHeader=0x0D22;
constexpr size_t QuestionLen=160;
constexpr uint8_t MaxRounds=15;
constexpr uint16_t JoinSeconds=300,AskSeconds=20,RevealSeconds=6,PauseSeconds=4,ResultSeconds=30;
constexpr int64_t RewardYang=250000;
constexpr uint32_t RewardDustVnum=59000;
constexpr uint8_t RewardDustCount=40;
constexpr uint16_t DefaultMaxPlayers=120;
enum Phase:uint8_t {Idle=0,Join=1,Question=2,Reveal=3,Result=4,Cancelled=5};
enum Answer:uint8_t {Unknown=0,O=1,X=2};

#pragma pack(push,1)
struct State {
    uint16_t header=GCHeader,length=sizeof(State);
    uint8_t phase=Idle,round=0,maxRounds=MaxRounds,answer=Unknown;
    uint16_t attenders=0,secondsLeft=0;
    char question[QuestionLen]{};
};
#pragma pack(pop)
static_assert(sizeof(State)==172,"OX quiz HUD wire layout");

constexpr bool Valid(const State& s){
    return s.header==GCHeader && s.length==sizeof(State) && s.phase<=Cancelled && s.answer<=X
        && s.round<=MaxRounds && s.maxRounds==MaxRounds;
}
// Question difficulty rises every five rounds: 1-5 -> 1, 6-10 -> 2, 11-15 -> 3.
constexpr uint8_t LevelForRound(uint8_t round){return uint8_t(round<=5?1:round<=10?2:3);}
// Winners get the reward only up to the gold cap; the rest is not paid out (never overflows).
constexpr int64_t PayableYang(int64_t current,int64_t reward,int64_t cap){
    return current>=cap?0:(cap-current<reward?cap-current:reward);
}
inline void CopyQuestion(char (&dst)[QuestionLen],const char* src){
    std::memset(dst,0,QuestionLen);
    if(src)std::strncpy(dst,src,QuestionLen-1);
}
}
