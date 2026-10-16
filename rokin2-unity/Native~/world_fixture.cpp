// Test-only bytes constructed from the production server structs and enums.
// Never compiled into a distribution plugin (ROKIN2_CRYPTO_TEST_FIXTURE=OFF).
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <vector>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#define API extern "C" __declspec(dllexport)
#else
#include "libthecore/typedef.h"
#define API extern "C" __attribute__((visibility("default")))
#endif
#include "game/packet_structs.h"
#include "common/emblem_packets.h"

namespace {
template<class T> std::vector<uint8_t> Encode(T packet, uint16_t header) {
    packet.header = header; packet.length = sizeof(T);
    const auto* bytes = reinterpret_cast<const uint8_t*>(&packet);
    return {bytes, bytes + sizeof(T)};
}
std::vector<uint8_t> Packet(int kind) {
    switch (kind) {
    case 0: {
        TPacketGCMainCharacter p{}; p.dwVID = 10001; p.wRaceNum = 4;
        std::strcpy(p.szName, "Tester"); std::strcpy(p.szBGMName, "town.ogg"); p.fBGMVol = 0.25f;
        p.lx = 150000; p.ly = 250000; p.lz = 30; p.empire = 2; p.skill_group = 1;
        return Encode(p, GC::MAIN_CHARACTER);
    }
    case 1: case 2: case 3: case 11: {
        TPacketGCCharacterAdd p{}; p.dwVID = 20002; p.wRaceNum = 101;
        p.bType = CHAR_TYPE_MONSTER; p.x = 150500; p.y = 250500; p.z = 30; p.angle = 90;
        p.bMovingSpeed = 80; p.bAttackSpeed = 85; p.dwAffectFlag[0] = 0x12345678; p.dwAffectFlag[1] = 0x87654321;
        if (kind == 2) { p.dwVID = 20003; p.wRaceNum = 8001; p.bType = CHAR_TYPE_STONE; p.bStateFlag = ADD_CHARACTER_STATE_DEAD; }
        if (kind == 3) { p.dwVID = 10001; p.wRaceNum = 4; p.bType = CHAR_TYPE_PC; p.x = 150000; p.y = 250000; }
        return Encode(p, GC::CHARACTER_ADD);
    }
    case 4: {
        TPacketGCMove p{}; p.dwVID = 20002; p.bFunc = FUNC_MOVE; p.bArg = 2; p.bRot = 18;
        p.lX = 150800; p.lY = 250900; p.dwTime = 0xfffffff0; p.dwDuration = 300;
        return Encode(p, GC::MOVE);
    }
    case 5: {
        TPacketGCSyncPosition p{}; p.header = GC::SYNC_POSITION;
        TPacketGCSyncPositionElement rows[2]{};
        rows[0].dwVID = 20002; rows[0].lX = -12345; rows[0].lY = 6789;
        rows[1].dwVID = 10001; rows[1].lX = 150600; rows[1].lY = 250700;
        p.length = sizeof(p) + sizeof(rows);
        std::vector<uint8_t> result(p.length);
        std::memcpy(result.data(), &p, sizeof(p)); std::memcpy(result.data() + sizeof(p), rows, sizeof(rows)); return result;
    }
    case 6: {
        TPacketGCDead p{}; p.vid = 20002; return Encode(p, GC::DEAD);
    }
    case 7: {
        TPacketGCItemGroundAdd p{}; p.dwVID = 30003; p.dwVnum = 60064; p.x = 150700; p.y = 250600; p.z = 20;
        return Encode(p, GC::ITEM_GROUND_ADD);
    }
    case 8: {
        TPacketGCItemOwnership p{}; p.dwVID = 30003; std::strcpy(p.szName, "Tester"); return Encode(p, GC::ITEM_OWNERSHIP);
    }
    case 9: {
        TPacketGCItemGroundDel p{}; p.dwVID = 30003; return Encode(p, GC::ITEM_GROUND_DEL);
    }
    case 10: {
        TPacketGCCharacterDelete p{}; p.id = 20002; return Encode(p, GC::CHARACTER_DEL);
    }
    case 12: {
        TPacketGCCharacterAdditionalInfo p{}; p.dwVID = 10001; p.dwLevel = 75; p.bEmpire = 2; std::strcpy(p.name, "Tester");
        return Encode(p, GC::CHAR_ADDITIONAL_INFO);
    }
    case 13: {
        TPacketGCItemSet p{}; p.pos.window_type = INVENTORY; p.pos.cell = 3; p.vnum = 60064; p.count = 1;
        return Encode(p, GC::ITEM_SET);
    }
    case 14: {
        EmblemNet::State p{}; p.resourceType=1; p.stacks=2; p.maxStacks=6; p.flags=EmblemNet::WindowOpen;
        p.remainingMs=800; p.totalMs=1250; return Encode(p, EmblemNet::GCState);
    }
    case 15: {
        TPlayerSkill skills[SKILL_MAX_NUM]{}; skills[1].bLevel=1;
        const auto* bytes=reinterpret_cast<const uint8_t*>(skills);
        return {bytes, bytes+sizeof(skills)};
    }
    default: return {};
    }
}
}

API int rokin_test_world_packet(int kind, uint8_t* output, int capacity) {
    const auto bytes = Packet(kind);
    if (!output || bytes.empty() || capacity < 0 || bytes.size() > static_cast<size_t>(capacity)) return 0;
    std::memcpy(output, bytes.data(), bytes.size()); return static_cast<int>(bytes.size());
}
