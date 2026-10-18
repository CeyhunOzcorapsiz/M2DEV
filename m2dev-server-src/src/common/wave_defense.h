#pragma once
#include <cstdint>
// C3 Kristal Savunması: a private copy of the retired empire-war arena (map 181). Waves spawn
// around an old seal; every wave monster alive near the seal drains it each second, so the party
// protects it by clearing waves quickly. Monsters come from the party's level band; above level
// 105 the arena runs at the K25 Usta/Efsane scaling. The first run of a day pays each member.
namespace WaveDefense {
#ifdef ENABLE_WAVE_DEFENSE
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0D2E,GCHeader=0x0D2F;
constexpr long ArenaMap=181;
constexpr uint32_t SealNpc=20073;               // "Eski Mühür"
constexpr uint8_t MaxWave=20;
constexpr int SealMax=10000;                    // integrity in 1/100 %
constexpr int DrainPerMonster=4;                // per second for each wave monster near the seal
constexpr int PressureRange=2500;
constexpr uint16_t PrepareSeconds=15,WaveSeconds=40,LastWaveSeconds=90,PauseSeconds=5,EndSeconds=15;
constexpr uint32_t StartCooldownSec=600;
constexpr int MinLevel=15;
enum Phase:uint8_t {Idle=0,Prepare=1,Wave=2,Pause=3,Victory=4,Defeat=5};
enum Action:uint8_t {Start=1};
enum Status:uint8_t {Ok=0,Invalid,LowLevel,NotLeader,InDungeon,NoArena,Cooldown,Failed};

struct Band {int minLevel;uint32_t pawns[6];uint32_t boss;};
// Named, regular monsters of each level band (mob_proto); bosses every fifth wave.
constexpr Band Bands[]={
    {1,{101,102,103,104,105,106},111},
    {16,{107,112,113,114,115,177},404},
    {30,{404,405,406,454,455,456},591},
    {45,{705,731,732,733,735,755},691},
    {60,{1101,1102,1103,1171,1172,1173},1191},
    {75,{1131,1132,1133,2401,2402,2403},1091},
    {90,{2404,2411,3001,3002,3003,3101},3090},
};
constexpr uint8_t BandCount=sizeof(Bands)/sizeof(Bands[0]);
constexpr uint8_t BandFor(int level){uint8_t b=0;for(uint8_t i=0;i<BandCount;++i)if(level>=Bands[i].minLevel)b=i;return b;}
// Above the highest monster band the K25 scaling makes the same monsters harder.
constexpr uint8_t DifficultyFor(int level){return uint8_t(level<=105?1:level<=200?2:3);}
constexpr int PawnsFor(uint8_t wave){const int n=5+wave/2;return n>15?15:n;}
constexpr bool BossWave(uint8_t wave){return wave>0 && wave%5==0;}
constexpr int Drain(int nearMonsters){return nearMonsters<=0?0:nearMonsters*DrainPerMonster;}
// Daily reward by waves cleared: Yang and Seal Dust (paid once per character per day).
constexpr int64_t RewardYang(uint8_t cleared){return cleared>=20?600000:cleared>=15?300000:cleared>=10?150000:cleared>=5?50000:0;}
constexpr uint8_t RewardDust(uint8_t cleared){return uint8_t(cleared>=20?60:cleared>=15?30:cleared>=10?20:cleared>=5?10:0);}
constexpr uint32_t DustVnum=59000;

#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=Start;};
struct State {uint16_t header=GCHeader,length=sizeof(State);uint32_t sequence=0;uint8_t status=Ok,phase=Idle,wave=0,maxWave=MaxWave;uint16_t seal=SealMax,alive=0,secondsLeft=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==9 && sizeof(State)==18,"Wave defense wire layout");
inline bool Valid(const Request& r){return r.header==CGHeader && r.length==sizeof(r) && r.sequence && r.action==Start;}
constexpr bool ValidState(const State& s){return s.header==GCHeader && s.length==sizeof(s) && s.phase<=Defeat && s.wave<=MaxWave && s.seal<=SealMax && s.status<=Failed;}
}
