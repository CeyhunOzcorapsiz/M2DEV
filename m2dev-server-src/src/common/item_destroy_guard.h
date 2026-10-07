#pragma once
#include <cstdint>
#include <string>

namespace ItemDestroyGuard
{
inline bool PlayerWindow(uint8_t window) { return window == 1 || window == 2 || window == 5 || window == 6; }
inline bool CachedRequest(uint32_t owner, uint8_t window, uint32_t actor)
{
    return actor != 0 && actor == owner && PlayerWindow(window);
}
inline bool ValidPostfix(const std::string& postfix)
{
    if (postfix.size() > 32) return false;
    for (unsigned char c : postfix)
        if (!(c == '_' || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')))
            return false;
    return true;
}
inline std::string CachedSQL(uint32_t id, uint32_t owner, uint8_t window, const std::string& postfix)
{
    if (!id || window < 1 || window > 6 || !ValidPostfix(postfix)) return {};
    return "DELETE FROM item" + postfix + " WHERE id=" + std::to_string(id) +
        " AND owner_id=" + std::to_string(owner) + " AND window=" + std::to_string(window);
}
inline std::string UncachedSQL(uint32_t id, uint32_t actor, const std::string& postfix)
{
    if (!id || !ValidPostfix(postfix)) return {};
    if (!actor)
        return "DELETE FROM item" + postfix + " WHERE id=" + std::to_string(id) + " AND owner_id=0";
    // SAFEBOX/MALL rows are owned by an account, while the request contains a PID.
    // Keep these ownership domains separate even if PID and account IDs coincide.
    return "DELETE i FROM item" + postfix + " i LEFT JOIN player" + postfix +
        " p ON p.id=" + std::to_string(actor) + " WHERE i.id=" + std::to_string(id) +
        " AND ((i.owner_id=" + std::to_string(actor) + " AND i.window IN (1,2,5,6))" +
        " OR (i.owner_id=p.account_id AND i.window IN (3,4)))";
}
}
