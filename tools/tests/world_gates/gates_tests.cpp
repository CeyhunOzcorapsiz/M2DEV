// World gates (common/world_gates.h, K30) and the hub start point (common/world_hub.h, K32).
#include "common/world_gates.h"
#include <cstdio>
#include <cstdlib>
using namespace WorldGates;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
static void Base(long map,uint32_t& x,uint32_t& y){
    if(map==WorldHub::MapIndex){x=WorldHub::BaseX;y=WorldHub::BaseY;}
    else if(map==Jayang){x=JayangBaseX;y=JayangBaseY;}
    else if(map==ThreeWay){x=ThreeWayBaseX;y=ThreeWayBaseY;}
    else{std::fprintf(stderr,"no base for map %ld\n",map);std::exit(1);}
}
int main(){
    for(const auto& g:Table){
        CHECK(g.x0<g.x1 && g.y0<g.y1 && g.map!=g.destMap);
        uint32_t bx,by;Base(g.destMap,bx,by);
        CHECK(g.destX>=bx && g.destY>=by);
        CHECK(DestinationClear(g,bx,by));                       // no bouncing between gates
        // Every gate has a way back: some gate on the destination map leads to this map.
        bool back=false;for(const auto& r:Table)back|=r.map==g.destMap && r.destMap==g.map;
        CHECK(back);
    }
    // Lookups: inside, on the open edge, other maps, dungeon instances.
    const Gate& south=Table[0];
    CHECK(Find(WorldHub::MapIndex,south.x0,south.y0)==&south && !Find(WorldHub::MapIndex,south.x1,south.y0));
    CHECK(!Find(WorldHub::MapIndex,south.x0-1,south.y0) && !Find(Jayang,south.x0,south.y0));
    CHECK(!Find(WorldHub::MapIndex*10000+1,south.x0,south.y0));
    // The hub start point is not a gate, and Üç Yol keeps its level band.
    CHECK(!Find(WorldHub::MapIndex,int32_t(WorldHub::StartX-WorldHub::BaseX),int32_t(WorldHub::StartY-WorldHub::BaseY)));
    CHECK(Table[1].destMap==ThreeWay && Table[1].minLevel==30);
    std::puts("world gates ok");
    return 0;
}
