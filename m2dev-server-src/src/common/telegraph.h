#pragma once
#include <cstdint>
// B4 boss telegraphs: when a monster skill lands after a delay, the server tells everyone nearby
// where (server pixel coordinates), how wide and in how many milliseconds, so the client can
// draw the warning that the hit really follows.
namespace Telegraph {
constexpr uint16_t GCHeader=0x0D30;
constexpr uint32_t MinDelayMs=300;            // shorter hits cannot be dodged; nothing is drawn
constexpr uint16_t DefaultRadius=300,MaxRadius=3000,MaxDelayMs=10000;
#pragma pack(push,1)
struct Warning {uint16_t header=GCHeader,length=sizeof(Warning);uint32_t vid=0;int32_t x=0,y=0;uint16_t radius=0,delayMs=0;};
#pragma pack(pop)
static_assert(sizeof(Warning)==20,"Telegraph wire layout");
constexpr bool Worth(uint32_t delayMs){return delayMs>=MinDelayMs && delayMs<=MaxDelayMs;}
constexpr uint16_t RadiusFor(int splashRange){return uint16_t(splashRange<=0?DefaultRadius:splashRange>MaxRadius?MaxRadius:splashRange);}
constexpr bool Valid(const Warning& w){return w.header==GCHeader && w.length==sizeof(w) && w.radius>0 && w.radius<=MaxRadius && Worth(w.delayMs);}
}
