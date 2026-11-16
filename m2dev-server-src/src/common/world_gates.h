#pragma once
#include <cstdint>
#include "world_hub.h"
// K30: walk-through gates between Yeşim Kapı and the zones. A player who walks into a gate's
// rectangle (map-local units) is warped to its destination (global units). The server checks
// every accepted move (CHARACTER::Move); nothing comes from the client. Pure data, unit-tested.
namespace WorldGates {
struct Gate {
    long map;                   // map index the rectangle belongs to
    int32_t x0,y0,x1,y1;        // map-local rectangle, half open
    long destMap;               // documented destination map (WarpSet finds it by position)
    uint32_t destX,destY;       // global
    uint8_t minLevel;
};
constexpr long Jayang=3,ThreeWay=64;
constexpr uint32_t JayangBaseX=307200,JayangBaseY=819200,ThreeWayBaseX=256000,ThreeWayBaseY=665600;
constexpr Gate Table[]={
    // City south gate road -> Jayang, east edge (where the old village warp landed).
    {WorldHub::MapIndex, 34000,46800,36000,48000, Jayang, JayangBaseX+93000,JayangBaseY+80300, 0},
    // City west gate road -> Üç Yol, open pocket by its north edge. Level band 30-60.
    {WorldHub::MapIndex, 3200,38000,4400,40000, ThreeWay, ThreeWayBaseX+145500,ThreeWayBaseY+9500, 30},
    // Jayang -> just inside the city south gate.
    {Jayang, 95000,79600,96400,81000, WorldHub::MapIndex, WorldHub::BaseX+35000,WorldHub::BaseY+44200, 0},
    // Üç Yol, at the old village warp -> just inside the city west gate.
    {ThreeWay, 146400,6600,147800,7800, WorldHub::MapIndex, WorldHub::BaseX+6800,WorldHub::BaseY+39000, 0},
};
inline const Gate* Find(long map,int32_t x,int32_t y){
    for(const auto& g:Table)
        if(g.map==map && x>=g.x0 && x<g.x1 && y>=g.y0 && y<g.y1)return &g;
    return nullptr;
}
// A destination must never sit inside another gate, or two gates would bounce a player.
inline bool DestinationClear(const Gate& g,uint32_t destBaseX,uint32_t destBaseY){
    return !Find(g.destMap,int32_t(g.destX-destBaseX),int32_t(g.destY-destBaseY));
}
constexpr uint32_t CooldownMs=3000;
}
