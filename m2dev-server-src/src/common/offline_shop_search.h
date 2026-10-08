#pragma once

#include <cstdint>
#include <cstring>

// Shared wire layout: CG/GC include their four-byte frame; GD/DG do not.
namespace OfflineShopSearch
{
constexpr uint16_t CGHeader = 0x0803;
constexpr uint16_t GCHeader = 0x0812;
constexpr uint16_t GDHeader = 0x9060;
constexpr uint16_t DGHeader = 0x9160;
constexpr unsigned MaxRows = 40;
constexpr unsigned KeywordBytes = 129;
enum : uint8_t { Success = 0, DatabaseError = 1 };

// A lifetime of zero is closed. Use wide arithmetic, including in SQL.
constexpr bool IsActive(uint32_t created, uint32_t duration, uint64_t now)
{
    return duration != 0 && uint64_t(created) + duration > now;
}
constexpr const char* ActiveSQL =
    "s.duration_sec > 0 AND CAST(s.created_at AS UNSIGNED) + "
    "CAST(s.duration_sec AS UNSIGNED) > UNIX_TIMESTAMP()";

// Only a complete, unsigned decimal keyword is treated as a vnum.
inline uint32_t ParseVnum(const char* keyword)
{
    uint64_t value = 0;
    if (!keyword || !*keyword)
        return 0;
    for (unsigned i = 0; i < KeywordBytes; ++i)
    {
        const unsigned char c = keyword[i];
        if (!c)
            return static_cast<uint32_t>(value);
        if (c < '0' || c > '9')
            return 0;
        value = value * 10 + c - '0';
        if (value > UINT32_MAX)
            return 0;
    }
    return 0;
}

#pragma pack(push, 1)
struct CGRequest
{
    uint16_t header;
    uint16_t length;
    char keyword[KeywordBytes];
};
struct GDRequest
{
    uint32_t player;
    uint32_t sequence;
    char keyword[KeywordBytes];
};
struct Row
{
    uint32_t id;
    uint32_t owner;
    uint32_t vnum;
    uint16_t count;
    int64_t price;
    char ownerName[25];
    char shopName[33];
};
struct DGResult
{
    uint32_t player;
    uint32_t sequence;
    uint8_t status;
    uint8_t count;
    Row rows[MaxRows];
};
struct GCResult
{
    uint16_t header;
    uint16_t length;
    uint8_t status;
    uint8_t count;
    Row rows[MaxRows];
};
#pragma pack(pop)
static_assert(sizeof(CGRequest) == 133);
static_assert(sizeof(GDRequest) == 137);
static_assert(sizeof(Row) == 80);
static_assert(sizeof(DGResult) == 3210);
static_assert(sizeof(GCResult) == 3206);
}
