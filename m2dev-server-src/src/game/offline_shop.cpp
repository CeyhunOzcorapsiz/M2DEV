#include "stdafx.h"

#ifdef ENABLE_OFFLINE_SHOP

#include "offline_shop.h"
#include "config.h"
#include "char.h"
#include "char_manager.h"
#include "item.h"
#include "item_manager.h"
#include "db.h"
#include "desc.h"
#include "desc_client.h"
#include "desc_manager.h"
#include "utils.h"
#include <algorithm>

// Column list shared by every query that rebuilds an item from offline_shop_item.
// Order: vnum, count, socket0-2, attr_type0/attr_value0 ... attr_type6/attr_value6
#define OFFSHOP_ITEM_DATA_COLUMNS \
	"vnum, count, socket0, socket1, socket2, " \
	"attr_type0, attr_value0, attr_type1, attr_value1, attr_type2, attr_value2, attr_type3, attr_value3, " \
	"attr_type4, attr_value4, attr_type5, attr_value5, attr_type6, attr_value6"

static bool IsQueryAffectedOne(const std::unique_ptr<SQLMsg>& pMsg)
{
	return pMsg && !pMsg->uiSQLErrno && pMsg->Get() && pMsg->Get()->uiAffectedRows == 1;
}

// Builds the item in memory from OFFSHOP_ITEM_DATA_COLUMNS starting at row[col]. Nothing touches the DB.
static LPITEM CreateItemFromRow(MYSQL_ROW row, int col)
{
	DWORD vnum = 0, count = 0;
	str_to_number(vnum, row[col]);
	str_to_number(count, row[col + 1]);

	LPITEM pkItem = ITEM_MANAGER::instance().CreateItem(vnum, count);
	if (!pkItem)
		return NULL;

	for (int i = 0; i < ITEM_SOCKET_MAX_NUM; ++i)
	{
		long socket = 0;
		str_to_number(socket, row[col + 2 + i]);
		pkItem->SetSocket(i, socket);
	}

	for (int i = 0; i < ITEM_ATTRIBUTE_MAX_NUM; ++i)
	{
		int type = 0, value = 0;
		str_to_number(type, row[col + 5 + i * 2]);
		str_to_number(value, row[col + 6 + i * 2]);
		pkItem->SetForceAttribute(i, (BYTE)type, (short)value);
	}

	return pkItem;
}

// The client splits command arguments on spaces, so names travel with '_' (the client turns them back).
static std::string ToCommandToken(const char* str)
{
	std::string s = (str && *str) ? str : "-";
	std::replace(s.begin(), s.end(), ' ', '_');
	return s;
}

static long long GetEarnedGold(DWORD dwOwnerPID)
{
	auto pMsg = DBManager::instance().DirectQuery("SELECT earned_gold FROM player.offline_shop WHERE owner_id = %u", dwOwnerPID);
	if (!pMsg || !pMsg->Get() || pMsg->Get()->uiNumRows == 0)
		return 0;

	MYSQL_ROW row = mysql_fetch_row(pMsg->Get()->pSQLResult);
	long long earnedGold = 0;
	if (row && row[0])
		str_to_number(earnedGold, row[0]);
	return earnedGold;
}

static int CountListedItems(DWORD dwOwnerPID)
{
	auto pMsg = DBManager::instance().DirectQuery("SELECT COUNT(*) FROM player.offline_shop_item WHERE owner_id = %u", dwOwnerPID);
	if (!pMsg || !pMsg->Get() || pMsg->Get()->uiNumRows == 0)
		return 0;

	MYSQL_ROW row = mysql_fetch_row(pMsg->Get()->pSQLResult);
	int count = 0;
	if (row && row[0])
		str_to_number(count, row[0]);
	return count;
}

COfflineShopManager::COfflineShopManager()
{
	Initialize();
}

COfflineShopManager::~COfflineShopManager()
{
}

void COfflineShopManager::Initialize()
{
}

void COfflineShopManager::OpenShop(LPCHARACTER ch, const char* szShopName, const std::vector<std::pair<BYTE, long long>>& itemsToSell)
{
	if (!ch || !ch->IsPC())
		return;

	if (ch->IsDead() || ch->GetExchange() || ch->GetMyShop() || ch->IsOpenSafebox())
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Ticaret veya baska bir pencere acikken pazar kuramazsiniz.");
		return;
	}

	if (!szShopName || !*szShopName)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Lutfen gecerli bir pazar basligi giriniz.");
		return;
	}

	if (itemsToSell.empty())
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Pazara koymak icin en az bir esya secmelisiniz.");
		return;
	}

	// The shop row is kept as a gold ledger after closing, so "active" means "has listed items".
	if (CountListedItems(ch->GetPlayerID()) > 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Zaten aktif bir cevrimdisi pazariniz var! Once mevcut pazarinizi kapatmalisiniz.");
		return;
	}

	char szEscapedName[65];
	DBManager::instance().EscapeString(szEscapedName, sizeof(szEscapedName), szShopName, strlen(szShopName));

	char szEscapedOwner[65];
	DBManager::instance().EscapeString(szEscapedOwner, sizeof(szEscapedOwner), ch->GetName(), strlen(ch->GetName()));

	int now = (int)get_global_time();
	int durationSec = 86400 * 3; // 3 days

	// earned_gold is left untouched on reopen so uncollected gold is never lost.
	auto pShopMsg = DBManager::instance().DirectQuery(
		"INSERT INTO player.offline_shop (owner_id, owner_name, shop_name, channel, map_index, duration_sec, earned_gold, created_at) "
		"VALUES (%u, '%s', '%s', %u, %d, %d, 0, %d) "
		"ON DUPLICATE KEY UPDATE owner_name = VALUES(owner_name), shop_name = VALUES(shop_name), channel = VALUES(channel), "
		"map_index = VALUES(map_index), duration_sec = VALUES(duration_sec), created_at = VALUES(created_at)",
		ch->GetPlayerID(), szEscapedOwner, szEscapedName, g_bChannel, ch->GetMapIndex(), durationSec, now
	);

	if (!pShopMsg || !pShopMsg->Get())
	{
		sys_err("OFFLINE_SHOP: shop row write failed for %s (%u)", ch->GetName(), ch->GetPlayerID());
		ch->ChatPacket(CHAT_TYPE_INFO, "Pazar kurulamadi, lutfen daha sonra tekrar deneyin.");
		return;
	}

	int listedCount = 0;

	for (const auto& itemPair : itemsToSell)
	{
		BYTE pos = itemPair.first;
		long long price = itemPair.second;
		if (price <= 0 || price > GOLD_MAX)
			continue;

		LPITEM pkItem = ch->GetInventoryItem(pos);
		if (!pkItem)
			continue;

		if (pkItem->IsEquipped() || pkItem->isLocked() || pkItem->IsExchanging())
			continue;

		if (IS_SET(pkItem->GetAntiFlag(), ITEM_ANTIFLAG_GIVE | ITEM_ANTIFLAG_MYSHOP))
		{
			ch->ChatPacket(CHAT_TYPE_INFO, "%s pazarda satilamaz.", pkItem->GetName());
			continue;
		}

		const TPlayerItemAttribute* a = pkItem->GetAttributes();

		auto pItemMsg = DBManager::instance().DirectQuery(
			"INSERT INTO player.offline_shop_item (owner_id, pos, vnum, count, price, socket0, socket1, socket2, "
			"attr_type0, attr_value0, attr_type1, attr_value1, attr_type2, attr_value2, attr_type3, attr_value3, "
			"attr_type4, attr_value4, attr_type5, attr_value5, attr_type6, attr_value6) "
			"VALUES (%u, %u, %u, %u, %lld, %ld, %ld, %ld, %u, %d, %u, %d, %u, %d, %u, %d, %u, %d, %u, %d, %u, %d)",
			ch->GetPlayerID(), pos, pkItem->GetVnum(), pkItem->GetCount(), price,
			pkItem->GetSocket(0), pkItem->GetSocket(1), pkItem->GetSocket(2),
			a[0].bType, a[0].sValue, a[1].bType, a[1].sValue, a[2].bType, a[2].sValue, a[3].bType, a[3].sValue,
			a[4].bType, a[4].sValue, a[5].bType, a[5].sValue, a[6].bType, a[6].sValue
		);

		// Only take the item once the listing is safely stored.
		if (!IsQueryAffectedOne(pItemMsg))
		{
			sys_err("OFFLINE_SHOP: listing insert failed for %s (%u) item %u vnum %u", ch->GetName(), ch->GetPlayerID(), pkItem->GetID(), pkItem->GetVnum());
			continue;
		}

		ITEM_MANAGER::instance().RemoveItem(pkItem, "OFFLINE_SHOP_DEPOSIT");
		++listedCount;
	}

	if (listedCount == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Pazara uygun esya eklenemedi.");
		SendMyShopInfo(ch);
		return;
	}

	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] '%s' pazar basariyla kuruldu! Oyundan ciksaniz dahi acik kalacaktir.", szShopName);
	ch->EffectPacket(SE_SUCCESS);
	SendMyShopInfo(ch);
}

// Moves as much earned gold as the character can hold. The DB decrement is conditional, so a sale landing in
// between is never wiped and gold is only granted for what was actually taken out of the ledger.
long long COfflineShopManager::WithdrawInternal(LPCHARACTER ch)
{
	long long earnedGold = GetEarnedGold(ch->GetPlayerID());
	if (earnedGold <= 0)
		return 0;

	long long room = static_cast<long long>(GOLD_MAX) - 1 - ch->GetGold();
	long long amount = std::min(earnedGold, room);
	if (amount <= 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde daha fazla Yang tasiyamazsiniz. Kasada %lld Yang bekliyor.", earnedGold);
		return 0;
	}

	auto pMsg = DBManager::instance().DirectQuery(
		"UPDATE player.offline_shop SET earned_gold = earned_gold - %lld WHERE owner_id = %u AND earned_gold >= %lld",
		amount, ch->GetPlayerID(), amount
	);

	if (!IsQueryAffectedOne(pMsg))
	{
		sys_err("OFFLINE_SHOP: withdraw of %lld failed for %s (%u)", amount, ch->GetName(), ch->GetPlayerID());
		return 0;
	}

	ch->PointChange(POINT_GOLD, static_cast<int>(amount));
	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] %lld Yang pazar kasanizdan cekildi!", amount);

	if (earnedGold > amount)
		ch->ChatPacket(CHAT_TYPE_INFO, "Kasada %lld Yang kaldi. Yer actiktan sonra tekrar cekebilirsiniz.", earnedGold - amount);

	return amount;
}

void COfflineShopManager::CloseShop(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	auto pItems = DBManager::instance().DirectQuery(
		"SELECT id, " OFFSHOP_ITEM_DATA_COLUMNS " FROM player.offline_shop_item WHERE owner_id = %u", ch->GetPlayerID()
	);

	int returnedCount = 0;
	int leftCount = 0;

	if (pItems && pItems->Get() && pItems->Get()->uiNumRows > 0)
	{
		MYSQL_ROW itemRow;
		while ((itemRow = mysql_fetch_row(pItems->Get()->pSQLResult)))
		{
			DWORD dwItemId = 0;
			str_to_number(dwItemId, itemRow[0]);

			LPITEM pkItem = CreateItemFromRow(itemRow, 1);
			if (!pkItem)
			{
				sys_err("OFFLINE_SHOP: cannot rebuild listing %u for %s (%u)", dwItemId, ch->GetName(), ch->GetPlayerID());
				++leftCount;
				continue;
			}

			// Leave the listing in place rather than dropping the item on the ground.
			if (ch->GetEmptyInventory(pkItem->GetSize()) == -1)
			{
				M2_DESTROY_ITEM(pkItem);
				++leftCount;
				continue;
			}

			// A buyer on another core may have taken it a moment ago; only the side that deletes the row gets the item.
			auto pDel = DBManager::instance().DirectQuery(
				"DELETE FROM player.offline_shop_item WHERE id = %u AND owner_id = %u", dwItemId, ch->GetPlayerID()
			);

			if (!IsQueryAffectedOne(pDel))
			{
				M2_DESTROY_ITEM(pkItem);
				continue;
			}

			ch->AutoGiveItem(pkItem);
			++returnedCount;
		}
	}

	long long withdrawn = WithdrawInternal(ch);

	if (returnedCount == 0 && leftCount == 0 && withdrawn == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Aktif bir cevrimdisi pazariniz bulunmuyor.");
		SendMyShopInfo(ch);
		return;
	}

	if (leftCount > 0)
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanteriniz dolu: %d esya pazarda kaldi. Yer acip pazari tekrar kapatin.", leftCount);
	else
		ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] Pazar kapatildi ve satilmayan %d esyaniz teslim edildi.", returnedCount);

	SendMyShopInfo(ch);
}

void COfflineShopManager::WithdrawGold(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	if (GetEarnedGold(ch->GetPlayerID()) <= 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Pazar kasanizda cekilecek Yang bulunmuyor.");
		return;
	}

	WithdrawInternal(ch);
	SendMyShopInfo(ch);
}

void COfflineShopManager::SendMyShopInfo(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	auto pMsg = DBManager::instance().DirectQuery("SELECT shop_name, earned_gold, duration_sec, created_at FROM player.offline_shop WHERE owner_id = %u", ch->GetPlayerID());
	if (!pMsg || !pMsg->Get() || pMsg->Get()->uiNumRows == 0)
	{
		// No shop
		ch->ChatPacket(CHAT_TYPE_COMMAND, "OfflineShopMyInfo 0 0 0 None");
		return;
	}

	MYSQL_ROW row = mysql_fetch_row(pMsg->Get()->pSQLResult);
	std::string shopName = ToCommandToken(row[0]);
	long long earnedGold = 0;
	int durationSec = 86400;
	int createdAt = 0;

	if (row[1]) str_to_number(earnedGold, row[1]);
	if (row[2]) durationSec = atoi(row[2]);
	if (row[3]) createdAt = atoi(row[3]);

	int now = (int)get_global_time();
	int remainSec = std::max<int>(0, (createdAt + durationSec) - now);

	// A closed shop keeps its row as a gold ledger; it is only "open" while items are listed.
	bool hasShop = CountListedItems(ch->GetPlayerID()) > 0;

	ch->ChatPacket(CHAT_TYPE_COMMAND, "OfflineShopMyInfo %d %lld %d %s", hasShop ? 1 : 0, earnedGold, hasShop ? remainSec : 0, shopName.c_str());

	if (!hasShop)
		return;

	// Send current selling items
	auto pItems = DBManager::instance().DirectQuery("SELECT id, vnum, count, price FROM player.offline_shop_item WHERE owner_id = %u", ch->GetPlayerID());
	if (pItems && pItems->Get())
	{
		MYSQL_ROW iRow;
		while ((iRow = mysql_fetch_row(pItems->Get()->pSQLResult)))
		{
			DWORD id = (DWORD)atoi(iRow[0]);
			DWORD vnum = (DWORD)atoi(iRow[1]);
			WORD count = (WORD)atoi(iRow[2]);
			long long price = 0;
			str_to_number(price, iRow[3]);

			ch->ChatPacket(CHAT_TYPE_COMMAND, "OfflineShopMyItem %u %u %u %lld", id, vnum, count, price);
		}
	}
}

void COfflineShopManager::SearchShops(LPCHARACTER ch, const char* keyword)
{
    if (!ch || !ch->IsPC() || !ch->GetDesc() || !db_clientdesc ||
        db_clientdesc->GetPhase() != PHASE_DBCLIENT)
        return;
    const auto now = get_dword_time();
    // One request per second per character; unsigned subtraction handles clock wrap.
    if (ch->m_offlineSearchSequence && now - ch->m_offlineSearchTime < 1000)
        return;
    OfflineShopSearch::GDRequest request{};
    request.player = ch->GetPlayerID();
    if (++m_searchSequence == 0)
        ++m_searchSequence;
    request.sequence = m_searchSequence;
    strlcpy(request.keyword, keyword ? keyword : "", sizeof(request.keyword));
    ch->m_offlineSearchSequence = request.sequence;
    ch->m_offlineSearchTime = now;
    db_clientdesc->DBPacket(OfflineShopSearch::GDHeader, ch->GetDesc()->GetHandle(), &request, sizeof(request));
}

void COfflineShopManager::ReceiveSearchResult(uint32_t handle, const OfflineShopSearch::DGResult& result)
{
    LPDESC desc = DESC_MANAGER::instance().FindByHandle(handle);
    LPCHARACTER ch = desc ? desc->GetCharacter() : nullptr;
    if (!ch || ch->GetPlayerID() != result.player ||
        ch->m_offlineSearchSequence != result.sequence || result.count > OfflineShopSearch::MaxRows ||
        result.status > OfflineShopSearch::DatabaseError)
        return;
    // A delayed result belongs only to the original request/session.
    if (get_dword_time() - ch->m_offlineSearchTime > 30000)
        return;
    OfflineShopSearch::GCResult packet{};
    packet.header = OfflineShopSearch::GCHeader;
    packet.length = sizeof(packet);
    packet.status = result.status;
    packet.count = result.count;
    for (unsigned i = 0; i < result.count; ++i)
    {
        packet.rows[i] = result.rows[i];
        packet.rows[i].ownerName[sizeof(packet.rows[i].ownerName) - 1] = '\0';
        packet.rows[i].shopName[sizeof(packet.rows[i].shopName) - 1] = '\0';
    }
    desc->Packet(&packet, sizeof(packet));
}

void COfflineShopManager::BuyItem(LPCHARACTER ch, DWORD dwOwnerPID, DWORD dwItemId)
{
	if (!ch || !ch->IsPC())
		return;

	if (ch->GetPlayerID() == dwOwnerPID)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Kendi pazarinizdaki esyayi satin alamazsiniz.");
		return;
	}

	auto pMsg = DBManager::instance().DirectQuery(
		"SELECT price, " OFFSHOP_ITEM_DATA_COLUMNS " FROM player.offline_shop_item WHERE id = %u AND owner_id = %u AND EXISTS (SELECT 1 FROM player.offline_shop s WHERE s.owner_id = offline_shop_item.owner_id AND %s)", dwItemId, dwOwnerPID, OfflineShopSearch::ActiveSQL
	);

	if (!pMsg || !pMsg->Get() || pMsg->Get()->uiNumRows == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu esya artik pazarda bulunmuyor veya satilmis.");
		return;
	}

	MYSQL_ROW row = mysql_fetch_row(pMsg->Get()->pSQLResult);
	long long price = 0;
	if (row[0]) str_to_number(price, row[0]);

	if (price <= 0 || price > GOLD_MAX)
	{
		sys_err("OFFLINE_SHOP: listing %u has invalid price %lld", dwItemId, price);
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu esya su anda satin alinamiyor.");
		return;
	}

	if (ch->GetGold() < price)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Yeterli Yang'a sahip degilsiniz! (Gereken: %lld Yang)", price);
		return;
	}

	// Build the item before touching the DB so a failure here leaves the listing intact.
	LPITEM pkItem = CreateItemFromRow(row, 1);
	if (!pkItem)
	{
		sys_err("OFFLINE_SHOP: cannot rebuild listing %u", dwItemId);
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu esya su anda satin alinamiyor.");
		return;
	}

	if (ch->GetEmptyInventory(pkItem->GetSize()) == -1)
	{
		M2_DESTROY_ITEM(pkItem);
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde yeterli bos alan yok!");
		return;
	}

	// Claim the listing. If another buyer or the owner got there first, nothing was deleted and we back out.
	auto pDel = DBManager::instance().DirectQuery(
		"DELETE FROM player.offline_shop_item WHERE id = %u AND owner_id = %u AND EXISTS (SELECT 1 FROM player.offline_shop s WHERE s.owner_id = offline_shop_item.owner_id AND %s)", dwItemId, dwOwnerPID, OfflineShopSearch::ActiveSQL
	);

	if (!IsQueryAffectedOne(pDel))
	{
		M2_DESTROY_ITEM(pkItem);
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu esya artik pazarda bulunmuyor veya satilmis.");
		return;
	}

	ch->PointChange(POINT_GOLD, -static_cast<int>(price));

	auto pCredit = DBManager::instance().DirectQuery(
		"UPDATE player.offline_shop SET earned_gold = earned_gold + %lld WHERE owner_id = %u", price, dwOwnerPID
	);
	if (!IsQueryAffectedOne(pCredit))
		sys_err("OFFLINE_SHOP: could not credit %lld gold to seller %u for listing %u", price, dwOwnerPID, dwItemId);

	sys_log(0, "OFFLINE_SHOP: %s (%u) bought listing %u vnum %u from %u for %lld",
		ch->GetName(), ch->GetPlayerID(), dwItemId, pkItem->GetVnum(), dwOwnerPID, price);

	ch->AutoGiveItem(pkItem);

	// Notify seller if online on this core
	LPCHARACTER pkSeller = CHARACTER_MANAGER::instance().FindByPID(dwOwnerPID);
	if (pkSeller)
	{
		pkSeller->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] %lld Yang degerinde bir esyaniz satildi!", price);
	}

	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] Esya basariyla satin alindi!");
	ch->EffectPacket(SE_SUCCESS);

	// Refresh search list
	SearchShops(ch, "");
}

#endif
