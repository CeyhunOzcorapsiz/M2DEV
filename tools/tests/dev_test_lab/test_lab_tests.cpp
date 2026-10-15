// U02 GM test lab regressions (common/dev_test_lab.h)
#include "common/dev_test_lab.h"
#include <cstdio>
#include <cstdlib>

using namespace DevTestLab;

#define CHECK(x) do { \
    if (!(x)) { \
        std::fprintf(stderr, "FAIL %s:%d %s\n", __FILE__, __LINE__, #x); \
        std::exit(1); \
    } \
} while(0)

int main()
{
    // 1. Wire layout and sizes
    CHECK(sizeof(Request) == 12);
    CHECK(sizeof(Info) == 28);
    CHECK(CGHeader == 0x03F0);
    CHECK(GCHeader == 0x03F1);

    Request defReq;
    CHECK(defReq.header == CGHeader);
    CHECK(defReq.length == sizeof(Request));
    CHECK(defReq.sequence == 0);
    CHECK(defReq.action == ActionNone);

    Info defInfo;
    CHECK(defInfo.header == GCHeader);
    CHECK(defInfo.length == sizeof(Info));
    CHECK(defInfo.status == StatusOk);
    CHECK(defInfo.inLab == 0);

    // 2. Request validation logic
    CHECK(!Valid(defReq)); // sequence == 0 is invalid

    Request r1;
    r1.sequence = 1;
    r1.action = ActionEnter;
    CHECK(Valid(r1));

    Request r2;
    r2.sequence = 2;
    r2.action = ActionExit;
    CHECK(Valid(r2));

    Request r3;
    r3.sequence = 3;
    r3.action = ActionSpawnStation;
    r3.station = StationNone;
    CHECK(!Valid(r3)); // StationNone is invalid for ActionSpawnStation

    r3.station = StationDummySingle;
    r3.param = ArmorHigh;
    CHECK(Valid(r3));

    r3.station = StationMobPack;
    CHECK(Valid(r3));

    r3.station = StationMetin;
    CHECK(Valid(r3));

    r3.station = StationBoss;
    CHECK(Valid(r3));

    r3.station = StationVFXCorner;
    CHECK(Valid(r3));

    r3.station = 99;
    CHECK(!Valid(r3)); // Out of range station

    Request r4;
    r4.sequence = 4;
    r4.action = ActionReset;
    CHECK(Valid(r4));

    Request r5;
    r5.sequence = 5;
    r5.action = ActionLoadKit;
    r5.param = KitPlus5;
    CHECK(Valid(r5));

    Request r6;
    r6.sequence = 6;
    r6.action = ActionDungeonStart;
    CHECK(Valid(r6));

    Request r7;
    r7.sequence = 7;
    r7.action = ActionDungeonReset;
    CHECK(Valid(r7));

    Request rBad;
    rBad.sequence = 8;
    rBad.action = 200; // Out of range action
    CHECK(!Valid(rBad));

    // 3. Security checks
    CHECK(!CanAccessLab(false)); // Non-GM rejected
    for(uint8_t level=0;level<RequiredGMLevel;++level) CHECK(!CanAccessLab(level));
    CHECK(CanAccessLab(RequiredGMLevel));
    CHECK(WorldX()==857400 && WorldY()==12600);
    CHECK(WorldX(110)>=LabBaseX && WorldX(142)<LabBaseX+25600);
    CHECK(WorldY(110)>=LabBaseY && WorldY(140)<LabBaseY+25600);
#ifdef ENABLE_DEV_TEST_LAB
    CHECK(IsLabMap(1120001) && !IsLabMap(10001));
#else
    CHECK(!IsLabMap(1120001));
#endif
    CHECK(KeepDuringTransfer(Entering) && KeepDuringTransfer(Leaving));
    CHECK(!KeepDuringTransfer(Active) && !KeepDuringTransfer(Closing));
    CHECK(SaturatingAdd(UINT32_MAX-3,10)==UINT32_MAX);

    // 4. Economy isolation
    CHECK(!IsEconomyAllowedInLab(true));  // In lab: trade, shop, vault blocked
    CHECK(IsEconomyAllowedInLab(false));  // Outside lab: normal economy allowed

    // 5. DPS Calculation
    CHECK(CalculateDPS(5000, 500) == 5000);   // <1s burst returns total damage
    CHECK(CalculateDPS(10000, 1000) == 10000); // 10k in 1s = 10,000 DPS
    CHECK(CalculateDPS(20000, 2000) == 10000); // 20k in 2s = 10,000 DPS
    CHECK(CalculateDPS(50000, 5000) == 10000); // 50k in 5s = 10,000 DPS
    CHECK(CalculateDPS(0, 5000) == 0);

    // 6. Dungeon stage flow
    CHECK(DungeonIdle == 0);
    CHECK(DungeonStage1_MobPack == 1);
    CHECK(DungeonStage2_Metin == 2);
    CHECK(DungeonStage3_Boss == 3);
    CHECK(DungeonCompleted == 4);

    std::puts("dev_test_lab: wire layout, packet sizes, validation, access security, economy isolation, DPS calculation passed");
    return 0;
}
