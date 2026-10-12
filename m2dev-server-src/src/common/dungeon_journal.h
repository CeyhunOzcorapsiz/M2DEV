#pragma once
#include <cstdint>
#include <cstring>

// CG/GC: uint16 header + uint16 total length, shared by server and client.
namespace DungeonJournal
{
constexpr uint16_t CGHeader = 0x0A70;
constexpr uint16_t GCHeader = 0x0A71;
constexpr unsigned MaxRows = 16;
constexpr unsigned NameBytes = 65;
enum Operation : uint8_t { List = 0, Travel = 1 };
enum State : uint8_t { Ready = 0, Level = 1, Cooldown = 2, Party = 3,
    Ticket = 4, Busy = 5, MapUnavailable = 6, RateLimited = 7, InvalidRequest = 8 };

constexpr uint8_t Evaluate(uint16_t level, uint16_t minimum, uint16_t maximum,
    uint8_t partyType, bool inParty, bool hasTicket, uint32_t remaining, bool busy)
{
    if (busy) return Busy;
    if (level < minimum || level > maximum) return Level;
    if (remaining) return Cooldown;
    if ((partyType == 1 && inParty) || (partyType == 2 && !inParty)) return Party;
    if (!hasTicket) return Ticket;
    return Ready;
}

#pragma pack(push, 1)
struct CGRequest
{
    uint16_t header;
    uint16_t length;
    uint8_t operation;
    uint8_t index;
    uint32_t sequence;
};
struct Row
{
    uint8_t index;
    uint16_t minimum;
    uint16_t maximum;
    uint8_t partyType;
    uint32_t ticket;
    uint16_t ticketCount;
    uint32_t cooldown;
    uint32_t remaining;
    uint32_t boss;
    uint8_t state;
    char name[NameBytes];
};
struct GCResult
{
    uint16_t header;
    uint16_t length;
    uint8_t operation;
    uint8_t status;
    uint32_t sequence;
    uint8_t count;
    Row rows[MaxRows];
};
#pragma pack(pop)
constexpr bool Valid(const CGRequest& request)
{
    return request.header == CGHeader && request.length == sizeof(CGRequest) && request.sequence &&
        ((request.operation == List && request.index == 0) ||
         (request.operation == Travel && request.index != 0));
}
inline bool Valid(const GCResult& result)
{
    if (result.header != GCHeader || result.length != sizeof(GCResult) || !result.sequence ||
        result.count > MaxRows || result.operation > Travel || result.status > InvalidRequest ||
        ((result.operation == Travel || result.status != Ready) && result.count)) return false;
    bool seen[256]{};
    for (unsigned i = 0; i < result.count; ++i)
    {
        const auto& row = result.rows[i];
        if (!row.index || seen[row.index] || row.minimum > row.maximum || row.partyType > 2 ||
            row.state > MapUnavailable || !std::memchr(row.name, 0, sizeof(row.name))) return false;
        seen[row.index] = true;
    }
    return true;
}
static_assert(sizeof(CGRequest) == 10);
static_assert(sizeof(Row) == 90);
static_assert(sizeof(GCResult) == 1451);
}
