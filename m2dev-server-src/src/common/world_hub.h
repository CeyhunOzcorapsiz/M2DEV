#pragma once
#include <cstdint>
// K30/K32: one city for everyone. New characters are created, and every kingdom starts and
// returns, in Yeşim Kapı (map 400). The start point is the dawn court of the generated map;
// tools/world/yesimkapi.py checks that its BASE + town match these numbers.
namespace WorldHub {
constexpr long MapIndex=400;
constexpr uint32_t BaseX=1280000,BaseY=1280000;
constexpr uint32_t StartX=BaseX+36000,StartY=BaseY+43000;
}
