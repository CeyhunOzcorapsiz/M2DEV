#pragma once
#include <cstdint>
namespace OfflineShopInfo
{
constexpr uint16_t CGHeader = 0x0804, GCHeader = 0x0813;
constexpr uint16_t GDHeader = 0x9061, DGHeader = 0x9161;
constexpr unsigned MaxRows = 256;
enum : uint8_t { Success = 0, DatabaseError = 1 };
constexpr uint64_t Remaining(uint32_t created, int32_t duration, uint64_t now)
{
    const uint64_t end = uint64_t(created) + (duration > 0 ? uint32_t(duration) : 0);
    return duration > 0 && end > now ? end - now : 0;
}
#pragma pack(push, 1)
struct CGRequest { uint16_t header; uint16_t length; };
struct GDRequest { uint32_t player; uint32_t sequence; };
struct Row { uint32_t id; uint32_t vnum; uint16_t count; int64_t price; };
struct Snapshot
{
    uint8_t status;
    uint8_t hasShop;
    uint16_t count;
    int64_t earnedGold;
    uint64_t remaining;
    char shopName[33];
    Row rows[MaxRows];
};
struct DGResult { uint32_t player; uint32_t sequence; Snapshot snapshot; };
struct GCResult { uint16_t header; uint16_t length; Snapshot snapshot; };
#pragma pack(pop)
inline bool Valid(const Snapshot& data)
{
    if (data.status > DatabaseError || data.count > MaxRows || data.hasShop > 1 ||
        data.earnedGold < 0 || data.shopName[32] != '\0')
        return false;
    if (data.status == DatabaseError)
        return data.count == 0;
    if (data.hasShop != (data.count > 0) || (!data.hasShop && data.remaining))
        return false;
    for (unsigned i = 0; i < data.count; ++i)
        if (!data.rows[i].id || !data.rows[i].vnum || !data.rows[i].count || data.rows[i].price <= 0)
            return false;
    return true;
}
static_assert(sizeof(CGRequest) == 4 && sizeof(GDRequest) == 8);
static_assert(sizeof(Row) == 18 && sizeof(Snapshot) == 4661);
static_assert(sizeof(DGResult) == 4669 && sizeof(GCResult) == 4665);
}
