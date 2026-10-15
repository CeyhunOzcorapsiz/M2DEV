#pragma once
#include <cstdint>
#include <cstring>

namespace DevTestLab {
#ifdef ENABLE_DEV_TEST_LAB
constexpr uint8_t Enabled = 1;
#else
constexpr uint8_t Enabled = 0;
#endif

constexpr uint16_t CGHeader = 0x03F0;
constexpr uint16_t GCHeader = 0x03F1;

constexpr int32_t LabMapIndex = 112; // metin2_map_duel (isolated arena instance)
constexpr int32_t LabBaseX = 844800;
constexpr int32_t LabBaseY = 0;

// Local center coordinates in map 112
constexpr int CenterX = 126;
constexpr int CenterY = 126;

constexpr int32_t WorldX(int32_t local=CenterX){return LabBaseX+local*100;}
constexpr int32_t WorldY(int32_t local=CenterY){return LabBaseY+local*100;}
constexpr bool IsLabMap(int32_t map){return Enabled && map>=10000 && map/10000==LabMapIndex;}
constexpr uint8_t RequiredGMLevel=5;
enum TransferState:uint8_t {Entering=1,Active,Leaving,Closing};
constexpr bool KeepDuringTransfer(uint8_t state){return state==Entering || state==Leaving;}
constexpr uint32_t SaturatingAdd(uint32_t value,uint32_t amount){return uint64_t(value)+amount>UINT32_MAX?UINT32_MAX:value+amount;}

// Vnums
constexpr uint32_t VnumDummyLowDef   = 11505; // Gold Frog (500k HP, stationary dummy)
constexpr uint32_t VnumDummyHighDef  = 11506; // Heavy Target (6M HP)
constexpr uint32_t VnumMobPack       = 101;   // Pack mob (Wild Dog / Ape)
constexpr uint32_t VnumMetinStone    = 8017;  // Metin of Murder
constexpr uint32_t VnumBoss          = 5127;  // Strong Leader Ape / Boss
constexpr uint32_t VnumVFXBeacon     = 12000; // Campfire particle beacon

enum Action : uint8_t {
    ActionNone = 0,
    ActionEnter = 1,
    ActionExit = 2,
    ActionSpawnStation = 3,
    ActionReset = 4,
    ActionLoadKit = 5,
    ActionDungeonStart = 6,
    ActionDungeonReset = 7,
};

enum StationKind : uint8_t {
    StationNone = 0,
    StationDummySingle = 1,
    StationMobPack = 2,
    StationMetin = 3,
    StationBoss = 4,
    StationVFXCorner = 5,
};

enum DummyArmorTier : uint8_t {
    ArmorLow = 0,   // ~50 def
    ArmorMid = 1,   // ~200 def
    ArmorHigh = 2,  // ~600 def
};

enum KitTier : uint8_t {
    KitPlus0 = 0,
    KitPlus5 = 1,
};

enum DungeonStage : uint8_t {
    DungeonIdle = 0,
    DungeonStage1_MobPack = 1,
    DungeonStage2_Metin = 2,
    DungeonStage3_Boss = 3,
    DungeonCompleted = 4,
    DungeonFailed = 5,
};

enum Status : uint8_t {
    StatusOk = 0,
    StatusNotGM = 1,
    StatusInvalid = 2,
    StatusAlreadyInLab = 3,
    StatusNotInLab = 4,
    StatusEconomyLocked = 5,
    StatusDungeonRunning = 6,
};

#pragma pack(push, 1)
struct Request {
    uint16_t header = CGHeader;
    uint16_t length = sizeof(Request);
    uint32_t sequence = 0;
    uint8_t action = ActionNone;
    uint8_t station = StationNone;
    uint8_t param = 0;
    uint8_t extra = 0;
};

struct Info {
    uint16_t header = GCHeader;
    uint16_t length = sizeof(Info);
    uint32_t sequence = 0;
    uint8_t status = StatusOk;
    uint8_t inLab = 0;
    uint8_t activeStation = StationNone;
    uint8_t dungeonStage = DungeonIdle;
    uint32_t dps = 0;
    uint32_t totalDamage = 0;
    uint32_t lastHitDamage = 0;
    uint16_t hitCount = 0;
    uint16_t remainingMobs = 0;
};
#pragma pack(pop)

static_assert(sizeof(Request) == 12, "DevTestLab Request wire size must be 12 bytes");
static_assert(sizeof(Info) == 28, "DevTestLab Info wire size must be 28 bytes");

inline bool Valid(const Request& r) {
    if (r.header != CGHeader || r.length != sizeof(r) || !r.sequence)
        return false;
    if (r.action < ActionEnter || r.action > ActionDungeonReset)
        return false;
    if (r.action == ActionSpawnStation && (r.station < StationDummySingle || r.station > StationVFXCorner))
        return false;
    if(r.extra || (r.action==ActionLoadKit && r.param>KitPlus5) || (r.action==ActionSpawnStation && r.station==StationDummySingle && r.param>ArmorHigh)) return false;
    return true;
}

// Security: Is character authorized to enter the test lab?
inline bool CanAccessLab(uint8_t gmLevel) {
    return gmLevel >= RequiredGMLevel;
}

// Economy isolation: check if economy actions are permitted
inline bool IsEconomyAllowedInLab(bool inLab) {
    return !inLab;
}

// Compute DPS safely
inline uint32_t CalculateDPS(uint32_t totalDamage, uint32_t elapsedMs) {
    if (elapsedMs < 1000)
        return totalDamage;
    return (uint32_t)((uint64_t)totalDamage * 1000 / elapsedMs);
}

} // namespace DevTestLab
