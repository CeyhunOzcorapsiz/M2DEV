#pragma once
#include <cstdint>
// Mühür motoru typed packets (K3): replaces the art_hud/art_vfx chat-command channel.
namespace EmblemNet {
constexpr uint16_t CGInput=0x0370,GCState=0x0371,GCVfx=0x0372;
enum InputAction:uint8_t {TempoStrike=1,CurrentShieldMode=2};
// flags of GCState
enum StateFlag:uint16_t {
    WindowOpen=1<<0,      // Tempo: timing windows of the last cast; remaining/total describe the cast timeline
    Mastery=1<<1,         // 6-piece resonance active
    Small=1<<2,           // 3-piece resonance active
    ShieldMode=1<<3,      // Life Current discharges as shields
    OathBase=1<<4         // bit OathBase<<n: oath in oath slot n (0..2) is kept
};
enum Effect:uint16_t {
    FxNone=0,FxTempo,FxWindRing,FxFault,FxGuard,FxPincer,FxToxin,FxHunter,FxTrap,FxPhantom,FxDebt,
    FxEmber,FxSpirit,FxBreath,FxCharm,FxOverload,FxCurrent,FxShadow,FxMax
};
#pragma pack(push,1)
struct Input {uint16_t header=CGInput,length=sizeof(Input);uint32_t sequence=0;uint8_t action=0;};
// resourceType = core school + 1 (0 = no core)
struct State {uint16_t header=GCState,length=sizeof(State);uint8_t resourceType=0,stacks=0,maxStacks=0,charges=0,maxCharges=0;uint16_t flags=0;uint32_t remainingMs=0,totalMs=0;};
struct Vfx {uint16_t header=GCVfx,length=sizeof(Vfx);uint32_t vid=0;uint16_t effectId=0;int32_t x=0,y=0;uint16_t radius=0;};
#pragma pack(pop)
static_assert(sizeof(Input)==9 && sizeof(State)==19 && sizeof(Vfx)==20,"Emblem wire layout");
inline bool Valid(const Input& p){return p.header==CGInput && p.length==sizeof(p) && p.sequence && (p.action==TempoStrike || p.action==CurrentShieldMode);}
}
