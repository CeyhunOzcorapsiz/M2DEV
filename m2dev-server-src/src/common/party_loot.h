#pragma once
#include <cstdint>
// D2.3 Parti ganimet kuralı: the party leader picks how ground loot from party kills is owned.
//   RoundRobin (default, the classic rule): owners rotate among members near the kill.
//   FreeForAll: whoever in the party picks the item up keeps it.
//   Random: each item goes to a random member near the kill.
// The rule lives on the party object of each core, like the experience share mode.
namespace PartyLoot {
#ifdef ENABLE_PARTY_LOOT
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x0D28,GCHeader=0x0D29;
enum Mode:uint8_t {RoundRobin=0,FreeForAll=1,Random=2,ModeCount=3};
constexpr int NearbyRange=3000;               // same reach as the classic rotation
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint8_t mode=RoundRobin;};
struct State {uint16_t header=GCHeader,length=sizeof(State);uint8_t mode=RoundRobin;};
#pragma pack(pop)
static_assert(sizeof(Request)==5 && sizeof(State)==5,"Party loot wire layout");
constexpr bool ValidMode(uint8_t m){return m<ModeCount;}
// Index of the member who owns a random drop among `nearby` candidates for roll `r` (0..nearby-1).
constexpr int RandomPick(int nearby,int roll){return nearby<=0?-1:(roll<0?0:roll>=nearby?nearby-1:roll);}
}
