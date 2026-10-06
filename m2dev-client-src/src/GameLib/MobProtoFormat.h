#pragma once

#include <cstddef>
#include <cstdint>
#include <cstring>

// On-disk, little-endian mob proto ABI shared by the client and DumpProto.
namespace mob_proto
{
constexpr std::uint32_t LegacyMagic = 0x54504d4d; // MMPT, 8-bit level
constexpr std::uint32_t Magic = 0x32504d4d;       // MMP2, 16-bit level
constexpr std::uint32_t LzoMagic = 0x5a4f434d;    // MCOZ

#pragma pack(push, 1)
struct SkillLevel
{
    std::uint32_t dwVnum;
    std::uint8_t bLevel;
};

template <typename Level>
struct Table
{
    std::uint32_t dwVnum;
    char szName[65];
    char szLocaleName[65];
    std::uint8_t bType, bRank, bBattleType;
    Level bLevel;
    std::uint8_t bSize;
    std::uint32_t dwGoldMin, dwGoldMax, dwExp, dwMaxHP;
    std::uint8_t bRegenCycle, bRegenPercent;
    std::uint16_t wDef;
    std::uint32_t dwAIFlag, dwRaceFlag, dwImmuneFlag;
    std::uint8_t bStr, bDex, bCon, bInt;
    std::uint32_t dwDamageRange[2];
    std::int16_t sAttackSpeed, sMovingSpeed;
    std::uint8_t bAggresiveHPPct;
    std::uint16_t wAggressiveSight, wAttackRange;
    char cEnchants[6];
    char cResists[11];
    std::uint32_t dwResurrectionVnum, dwDropItemVnum;
    std::uint8_t bMountCapacity, bOnClickType, bEmpire;
    char szFolder[65];
    float fDamMultiply;
    std::uint32_t dwSummonVnum, dwDrainSP, dwMonsterColor, dwPolymorphItemVnum;
    SkillLevel Skills[5];
    std::uint8_t bBerserkPoint, bStoneSkinPoint, bGodSpeedPoint, bDeathBlowPoint, bRevivePoint;
};

struct Header
{
    std::uint32_t magic, count, dataSize;
};

struct LzoHeader
{
    std::uint32_t magic, encryptSize, compressedSize, realSize;
};
#pragma pack(pop)

using LegacyTable = Table<std::uint8_t>;
using MobTable = Table<std::uint16_t>;
static_assert(sizeof(LegacyTable) == 335 && sizeof(MobTable) == 336, "Mob proto ABI changed");
static_assert(sizeof(SkillLevel) == 5 && sizeof(Header) == 12 && sizeof(LzoHeader) == 16);

inline std::size_t RecordSize(std::uint32_t magic)
{
    return magic == Magic ? sizeof(MobTable) : magic == LegacyMagic ? sizeof(LegacyTable) : 0;
}

// Validate both headers before CLZO allocates or reads the compressed input.
inline bool ValidateFile(const void* data, std::size_t size, Header& header)
{
    if (!data || size < sizeof(Header) + sizeof(LzoHeader) + sizeof(std::uint32_t))
        return false;
    std::memcpy(&header, data, sizeof(header));
    const auto recordSize = RecordSize(header.magic);
    if (!recordSize || !header.count || header.count > 100000 ||
        header.dataSize != size - sizeof(Header))
        return false;
    LzoHeader lzo;
    std::memcpy(&lzo, static_cast<const std::uint8_t*>(data) + sizeof(Header), sizeof(lzo));
    if (lzo.magic != LzoMagic || lzo.realSize != header.count * recordSize || !lzo.compressedSize)
        return false;
    const std::size_t available = header.dataSize - sizeof(LzoHeader);
    if (lzo.encryptSize)
        return lzo.encryptSize % 8 == 0 && lzo.encryptSize <= available &&
            lzo.encryptSize >= sizeof(std::uint32_t) &&
            lzo.compressedSize <= lzo.encryptSize - sizeof(std::uint32_t);
    return available >= sizeof(std::uint32_t) &&
        lzo.compressedSize <= available - sizeof(std::uint32_t);
}

inline bool DecodeRecord(const void* data, std::size_t size, std::uint32_t magic, MobTable& result)
{
    if (!data || size != RecordSize(magic) || !size)
        return false;
    if (magic == Magic)
        std::memcpy(&result, data, sizeof(result));
    else
    {
        // The only ABI difference is the additional high byte of bLevel.
        constexpr auto levelOffset = offsetof(MobTable, bLevel);
        std::memset(&result, 0, sizeof(result));
        std::memcpy(&result, data, levelOffset + 1);
        std::memcpy(reinterpret_cast<std::uint8_t*>(&result) + levelOffset + 2,
            static_cast<const std::uint8_t*>(data) + levelOffset + 1,
            sizeof(LegacyTable) - levelOffset - 1);
    }
    result.szName[64] = result.szLocaleName[64] = result.szFolder[64] = '\0';
    return true;
}
}
