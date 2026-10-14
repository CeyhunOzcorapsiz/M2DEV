#pragma once
#include <cstdint>
// K17 kısa zindan akışı (Revizyon 08): a dungeon quest sets one stage goal at a time
// (d.set_goal); the server counts it, shows it on every member's HUD and, 1.5 s after the goal
// is reached, fires the quest's named server timer so the next stage starts by itself.
// No keys, pillars or door hunts are needed for a stage to advance.
namespace DungeonFlow {
#ifdef ENABLE_DUNGEON_FLOW
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t GCHeader=0x03A0;
constexpr uint32_t AdvanceDelayMs=1500;
enum Kind:uint8_t {NoGoal=0,Monsters=1,Stones=2,Bosses=3};
struct Goal {uint8_t stage=0,kind=NoGoal;uint16_t target=0,progress=0;uint32_t startedAt=0;uint16_t limitSec=0;bool cleared=false;};
// Counts one kill against the goal. Returns true exactly once: when this kill completes the goal.
constexpr bool Matches(uint8_t kind,bool stone,bool boss){
    return kind==Stones?stone:kind==Bosses?boss:kind==Monsters?(!stone && !boss):false;
}
inline bool Count(Goal& g,bool stone,bool boss){
    if(g.kind==NoGoal || g.cleared || !Matches(g.kind,stone,boss))return false;
    if(g.progress<g.target)++g.progress;
    if(g.progress>=g.target){g.cleared=true;return true;}
    return false;
}
constexpr bool ValidGoal(uint8_t kind,int target){return kind>=Monsters && kind<=Bosses && target>0 && target<=60000;}
#pragma pack(push,1)
struct Hud {uint16_t header=GCHeader,length=sizeof(Hud);uint8_t stage=0,kind=0;uint16_t progress=0,target=0,elapsedSec=0,limitSec=0;uint8_t cleared=0;};
#pragma pack(pop)
static_assert(sizeof(Hud)==15,"Dungeon HUD wire layout");
}
