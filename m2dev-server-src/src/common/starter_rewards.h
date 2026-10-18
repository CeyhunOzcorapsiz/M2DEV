#pragma once
#include <cstdint>
namespace StarterRewards {
constexpr uint32_t TownScroll=60083;
constexpr uint32_t HorseBook=60089;
constexpr uint32_t FirstChest=50187;   // Çırak Sandığı I; opens into the rest of the level-gated chain
constexpr bool IsBound(uint32_t vnum) { return (vnum>=60064 && vnum<60128) || (vnum>=1205000 && vnum<=1205150); }
#ifdef ENABLE_STARTER_FLOW
constexpr bool Enabled=true;
#else
constexpr bool Enabled=false;
#endif
}
