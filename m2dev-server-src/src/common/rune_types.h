#pragma once
#include <cstdint>
// Rün Çemberi (K29) shared types. tools/emblem/compile_runes.py reads the enum lists below to
// validate docs/design/runes/catalog.json, so the names here are the catalog vocabulary.
// Units: basis points (10000 = 100%), milliseconds, world units (100 = 1 m).
namespace Rune {
constexpr uint8_t SlotCount=6,MaxDepth=3,MaxParams=4,MaxLevel=5;
constexpr uint32_t VnumBase=300000,VnumLast=300999;

// trigger names: none crit kill skill_cast skill_area dodge_or_block hit_taken resource_full stage_clear signal
enum class Trigger:uint8_t {None,Crit,Kill,SkillCast,SkillArea,DodgeOrBlock,HitTaken,ResourceFull,StageClear,Signal};
// signal names: none spark echo essence shadow pulse
enum class Signal:uint8_t {None,Spark,Echo,Essence,Shadow,Pulse,Count};
// emit_when names: always crit
enum class EmitWhen:uint8_t {Always,Crit};
// action names: none burn burn_spread chain chain_spark_return repeat repeat_second_target orb orb_magnet burst burst_stun haste mist_cloud dagger dagger_jump pull pull_expose shield shield_retort split_hit channel_wave ring
enum class Action:uint8_t {None,Burn,BurnSpread,Chain,ChainSparkReturn,Repeat,RepeatSecondTarget,Orb,OrbMagnet,Burst,BurstStun,
    Haste,MistCloud,Dagger,DaggerJump,Pull,PullExpose,Shield,ShieldRetort,SplitHit,ChannelWave,Ring};

struct Effect {Action action=Action::None;int32_t p[MaxParams]{};};
struct Def {
    uint16_t id;const char* key;
    Trigger trigger;Signal need;uint8_t count;    // count = signals needed when trigger == Signal
    uint16_t icd;Signal emit;EmitWhen emitWhen;
    bool skillRune;
    Effect effect,awaken;                          // awaken = second mechanic at MaxLevel
};
}
