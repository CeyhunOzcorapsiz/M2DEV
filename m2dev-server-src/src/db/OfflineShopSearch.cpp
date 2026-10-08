#include "stdafx.h"
#ifdef ENABLE_OFFLINE_SHOP
#include "OfflineShopSearch.h"
#include "DBManager.h"
#include "Peer.h"
#include "QID.h"
#include <memory>
#include <string>
#include <limits>
#include <cstdlib>
#include <cerrno>

namespace OfflineShopDB
{
namespace
{
struct Context
{
    uint32_t handle;
    uint32_t player;
    uint32_t sequence;
};

bool Number(const char* text, uint64_t maximum, uint64_t& value)
{
    if (!text || !*text || *text == '-')
        return false;
    char* end = nullptr;
    errno = 0;
    const auto parsed = std::strtoull(text, &end, 10);
    if (errno || *end || parsed > maximum)
        return false;
    value = parsed;
    return true;
}
}

void Search(CPeer* peer, uint32_t handle, const OfflineShopSearch::GDRequest& request)
{
    if (!request.player || !request.sequence || request.keyword[OfflineShopSearch::KeywordBytes - 1] != '\0')
        return;
    const auto vnum = OfflineShopSearch::ParseVnum(request.keyword);
    std::string query =
        "SELECT i.id,i.owner_id,s.owner_name,s.shop_name,i.vnum,i.count,i.price "
        "FROM player.offline_shop_item i JOIN player.offline_shop s ON s.owner_id=i.owner_id WHERE ";
    query += OfflineShopSearch::ActiveSQL;
    if (vnum)
        query += " AND i.vnum=" + std::to_string(vnum);
    else if (request.keyword[0])
    {
        // Hex literal prevents SQL injection independently of sql_mode/connection escaping.
        constexpr char hex[] = "0123456789abcdef";
        std::string encoded;
        for (unsigned i = 0; request.keyword[i]; ++i)
        {
            const auto c = static_cast<unsigned char>(request.keyword[i]);
            encoded += hex[c >> 4];
            encoded += hex[c & 15];
        }
        const std::string pattern = "CONCAT('%',CONVERT(X'" + encoded + "' USING utf8mb4),'%')";
        query += " AND (s.shop_name LIKE " + pattern + " OR s.owner_name LIKE " + pattern + ")";
    }
    query += " ORDER BY i.id DESC LIMIT 40";
    CDBManager::instance().ReturnQuery(query.c_str(), QID_OFFLINE_SHOP_SEARCH,
        peer->GetHandle(), new Context{handle, request.player, request.sequence});
}

void MyInfo(CPeer* peer, uint32_t handle, const OfflineShopInfo::GDRequest& request)
{
    if (!request.player || !request.sequence)
        return;
    // One bounded, consistent read; no game-thread SQL and no data mutations.
    const std::string query =
        "SELECT s.shop_name,s.earned_gold,CASE WHEN s.duration_sec>0 THEN "
        "GREATEST(CAST(s.created_at AS SIGNED)+CAST(s.duration_sec AS SIGNED)-"
        "CAST(UNIX_TIMESTAMP() AS SIGNED),0) ELSE 0 END,i.id,i.vnum,i.count,i.price "
        "FROM player.offline_shop s LEFT JOIN player.offline_shop_item i ON i.owner_id=s.owner_id "
        "WHERE s.owner_id=" + std::to_string(request.player) + " ORDER BY i.id LIMIT 257";
    CDBManager::instance().ReturnQuery(query.c_str(), QID_OFFLINE_SHOP_INFO,
        peer->GetHandle(), new Context{handle, request.player, request.sequence});
}

void InfoResult(CPeer* peer, SQLMsg* message)
{
    auto* info = static_cast<CQueryInfo*>(message->pvUserData);
    std::unique_ptr<Context> context(static_cast<Context*>(info->pvData));
    if (!peer)
        return;
    OfflineShopInfo::DGResult result{};
    result.player = context->player;
    result.sequence = context->sequence;
    auto& snapshot = result.snapshot;
    auto* sql = message->Get();
    bool valid = !message->uiSQLErrno && sql && sql->pSQLResult &&
        mysql_num_fields(sql->pSQLResult) == 7;
    if (valid)
    {
        MYSQL_ROW row;
        while ((row = mysql_fetch_row(sql->pSQLResult)))
        {
            uint64_t earned, remaining;
            if (!Number(row[1], INT64_MAX, earned) || !Number(row[2], UINT64_MAX, remaining))
            { valid = false; break; }
            snapshot.earnedGold = static_cast<int64_t>(earned);
            snapshot.remaining = remaining;
            strlcpy(snapshot.shopName, row[0] ? row[0] : "", sizeof(snapshot.shopName));
            if (!row[3])
                continue; // A ledger row without any listed items is still valid.
            uint64_t id, vnum, count, price;
            if (snapshot.count == OfflineShopInfo::MaxRows ||
                !Number(row[3], UINT32_MAX, id) || !id ||
                !Number(row[4], UINT32_MAX, vnum) || !vnum ||
                !Number(row[5], UINT16_MAX, count) || !count ||
                !Number(row[6], INT64_MAX, price) || !price)
            { valid = false; break; }
            auto& item = snapshot.rows[snapshot.count++];
            item = {static_cast<uint32_t>(id), static_cast<uint32_t>(vnum),
                static_cast<uint16_t>(count), static_cast<int64_t>(price)};
        }
    }
    snapshot.hasShop = snapshot.count > 0;
    if (!snapshot.hasShop) snapshot.remaining = 0;
    if (!valid)
    {
        snapshot = {};
        snapshot.status = OfflineShopInfo::DatabaseError;
    }
    peer->EncodeHeader(OfflineShopInfo::DGHeader, context->handle, sizeof(result));
    peer->Encode(&result, sizeof(result));
}

void Result(CPeer* peer, SQLMsg* message)
{
    auto* info = static_cast<CQueryInfo*>(message->pvUserData);
    std::unique_ptr<Context> context(static_cast<Context*>(info->pvData));
    // The peer can disappear while the worker is executing. Always release its context.
    if (!peer)
        return;
    OfflineShopSearch::DGResult result{};
    result.player = context->player;
    result.sequence = context->sequence;
    auto* sql = message->Get();
    if (message->uiSQLErrno || !sql || !sql->pSQLResult || mysql_num_fields(sql->pSQLResult) != 7)
        result.status = OfflineShopSearch::DatabaseError;
    else
    {
        MYSQL_ROW row;
        while (result.count < OfflineShopSearch::MaxRows && (row = mysql_fetch_row(sql->pSQLResult)))
        {
            uint64_t id, owner, vnum, count, price;
            if (!Number(row[0], UINT32_MAX, id) || !id ||
                !Number(row[1], UINT32_MAX, owner) || !owner ||
                !Number(row[4], UINT32_MAX, vnum) || !vnum ||
                !Number(row[5], UINT16_MAX, count) || !count ||
                !Number(row[6], GOLD_MAX, price) || !price)
                continue;
            auto& target = result.rows[result.count++];
            target.id = static_cast<uint32_t>(id);
            target.owner = static_cast<uint32_t>(owner);
            target.vnum = static_cast<uint32_t>(vnum);
            target.count = static_cast<uint16_t>(count);
            target.price = static_cast<int64_t>(price);
            strlcpy(target.ownerName, row[2] ? row[2] : "", sizeof(target.ownerName));
            strlcpy(target.shopName, row[3] ? row[3] : "", sizeof(target.shopName));
        }
    }
    peer->EncodeHeader(OfflineShopSearch::DGHeader, context->handle, sizeof(result));
    peer->Encode(&result, sizeof(result));
}
}
#endif
