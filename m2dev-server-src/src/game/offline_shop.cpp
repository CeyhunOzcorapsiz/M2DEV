#include "stdafx.h"

#ifdef ENABLE_OFFLINE_SHOP

#include "offline_shop.h"
#include "config.h"
#include "char.h"
#include "char_manager.h"
#include "item.h"
#include "item_manager.h"
#include "db.h"
#include "utils.h"
#include <algorithm>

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

	// Check if player already has an open offline shop
	auto pCheck = DBManager::instance().DirectQuery("SELECT owner_id FROM player.offline_shop WHERE owner_id = %u", ch->GetPlayerID());
	if (pCheck && pCheck->Get() && pCheck->Get()->uiNumRows > 0)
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

	// Insert main shop record
	DBManager::instance().DirectQuery(
		"INSERT INTO player.offline_shop (owner_id, owner_name, shop_name, channel, map_index, duration_sec, earned_gold, created_at) "
		"VALUES (%u, '%s', '%s', %u, %d, %d, 0, %d)",
		ch->GetPlayerID(), szEscapedOwner, szEscapedName, g_bChannel, ch->GetMapIndex(), durationSec, now
	);

	// Insert each item
	for (const auto& itemPair : itemsToSell)
	{
		BYTE pos = itemPair.first;
		long long price = itemPair.second;
		if (price <= 0)
			continue;

		LPITEM pkItem = ch->GetInventoryItem(pos);
		if (!pkItem)
			continue;

		if (pkItem->IsEquipped() || pkItem->isLocked() || pkItem->IsExchanging())
			continue;

		// Extract sockets and attributes
		long s0 = pkItem->GetSocket(0);
		long s1 = pkItem->GetSocket(1);
		long s2 = pkItem->GetSocket(2);

		BYTE aType0 = pkItem->GetAttributeType(0); short aVal0 = pkItem->GetAttributeValue(0);
		BYTE aType1 = pkItem->GetAttributeType(1); short aVal1 = pkItem->GetAttributeValue(1);
		BYTE aType2 = pkItem->GetAttributeType(2); short aVal2 = pkItem->GetAttributeValue(2);
		BYTE aType3 = pkItem->GetAttributeType(3); short aVal3 = pkItem->GetAttributeValue(3);
		BYTE aType4 = pkItem->GetAttributeType(4); short aVal4 = pkItem->GetAttributeValue(4);

		DWORD dwVnum = pkItem->GetVnum();
		WORD wCount = pkItem->GetCount();

		// Insert into DB
		DBManager::instance().DirectQuery(
			"INSERT INTO player.offline_shop_item (owner_id, pos, vnum, count, price, socket0, socket1, socket2, "
			"attr_type0, attr_value0, attr_type1, attr_value1, attr_type2, attr_value2, attr_type3, attr_value3, attr_type4, attr_value4) "
			"VALUES (%u, %u, %u, %u, %lld, %ld, %ld, %ld, %u, %d, %u, %d, %u, %d, %u, %d, %u, %d)",
			ch->GetPlayerID(), pos, dwVnum, wCount, price, s0, s1, s2,
			aType0, aVal0, aType1, aVal1, aType2, aVal2, aType3, aVal3, aType4, aVal4
		);

		// Remove from inventory
		ITEM_MANAGER::instance().RemoveItem(pkItem, "OFFLINE_SHOP_DEPOSIT");
	}

	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] '%s' pazar basariyla kuruldu! Oyundan ciksanz dahi acik kalacaktir.", szShopName);
	ch->EffectPacket(SE_SUCCESS);
	SendMyShopInfo(ch);
}

void COfflineShopManager::CloseShop(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	auto pMsg = DBManager::instance().DirectQuery("SELECT owner_id, earned_gold FROM player.offline_shop WHERE owner_id = %u", ch->GetPlayerID());
	if (!pMsg || !pMsg->Get() || pMsg->Get()->uiNumRows == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Aktif bir cevrimdisi pazariniz bulunmuyor.");
		return;
	}

	MYSQL_ROW row = mysql_fetch_row(pMsg->Get()->pSQLResult);
	long long earnedGold = 0;
	if (row && row[1])
		str_to_number(earnedGold, row[1]);

	// Give back earned gold
	if (earnedGold > 0)
	{
		ch->PointChange(POINT_GOLD, earnedGold);
		ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] Pazar kasanizdaki %lld Yang envanterinize aktarildi.", earnedGold);
	}

	// Fetch all remaining unsold items
	auto pItems = DBManager::instance().DirectQuery(
		"SELECT vnum, count, socket0, socket1, socket2, attr_type0, attr_value0, attr_type1, attr_value1, "
		"attr_type2, attr_value2, attr_type3, attr_value3, attr_type4, attr_value4 "
		"FROM player.offline_shop_item WHERE owner_id = %u", ch->GetPlayerID()
	);

	if (pItems && pItems->Get())
	{
		MYSQL_ROW itemRow;
		while ((itemRow = mysql_fetch_row(pItems->Get()->pSQLResult)))
		{
			DWORD vnum = (DWORD)atoi(itemRow[0]);
			WORD count = (WORD)atoi(itemRow[1]);
			LPITEM pkItem = ITEM_MANAGER::instance().CreateItem(vnum, count);
			if (pkItem)
			{
				pkItem->SetSocket(0, atol(itemRow[2]));
				pkItem->SetSocket(1, atol(itemRow[3]));
				pkItem->SetSocket(2, atol(itemRow[4]));

				pkItem->SetForceAttribute(0, (BYTE)atoi(itemRow[5]), (short)atoi(itemRow[6]));
				pkItem->SetForceAttribute(1, (BYTE)atoi(itemRow[7]), (short)atoi(itemRow[8]));
				pkItem->SetForceAttribute(2, (BYTE)atoi(itemRow[9]), (short)atoi(itemRow[10]));
				pkItem->SetForceAttribute(3, (BYTE)atoi(itemRow[11]), (short)atoi(itemRow[12]));
				pkItem->SetForceAttribute(4, (BYTE)atoi(itemRow[13]), (short)atoi(itemRow[14]));

				ch->AutoGiveItem(pkItem);
			}
		}
	}

	// Delete from DB
	DBManager::instance().DirectQuery("DELETE FROM player.offline_shop_item WHERE owner_id = %u", ch->GetPlayerID());
	DBManager::instance().DirectQuery("DELETE FROM player.offline_shop WHERE owner_id = %u", ch->GetPlayerID());

	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] Pazar basariyla kapatildi ve satilmayan tum esyalariniz teslim edildi.");
	SendMyShopInfo(ch);
}

void COfflineShopManager::WithdrawGold(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	auto pMsg = DBManager::instance().DirectQuery("SELECT earned_gold FROM player.offline_shop WHERE owner_id = %u", ch->GetPlayerID());
	if (!pMsg || !pMsg->Get() || pMsg->Get()->uiNumRows == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Aktif bir cevrimdisi pazariniz yok.");
		return;
	}

	MYSQL_ROW row = mysql_fetch_row(pMsg->Get()->pSQLResult);
	long long earnedGold = 0;
	if (row && row[0])
		str_to_number(earnedGold, row[0]);

	if (earnedGold <= 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Pazar kasanizda cekilecek Yang bulunmuyor.");
		return;
	}

	ch->PointChange(POINT_GOLD, earnedGold);
	DBManager::instance().DirectQuery("UPDATE player.offline_shop SET earned_gold = 0 WHERE owner_id = %u", ch->GetPlayerID());
	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Cevrimdisi Pazar] %lld Yang pazar kasanizdan cekildi!", earnedGold);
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
	const char* shopName = row[0] ? row[0] : "Pazar";
	long long earnedGold = 0;
	int durationSec = 86400;
	int createdAt = 0;

	if (row[1]) str_to_number(earnedGold, row[1]);
	if (row[2]) durationSec = atoi(row[2]);
	if (row[3]) createdAt = atoi(row[3]);

	int now = (int)get_global_time();
	int remainSec = std::max<int>(0, (createdAt + durationSec) - now);

	ch->ChatPacket(CHAT_TYPE_COMMAND, "OfflineShopMyInfo 1 %lld %d %s", earnedGold, remainSec, shopName);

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

void COfflineShopManager::SearchShops(LPCHARACTER ch, const char* szKeyword)
{
	if (!ch || !ch->IsPC())
		return;

	char query[512];
	if (!szKeyword || !*szKeyword)
	{
		snprintf(query, sizeof(query),
			"SELECT i.id, i.owner_id, s.owner_name, s.shop_name, i.vnum, i.count, i.price "
			"FROM player.offline_shop_item i JOIN player.offline_shop s ON i.owner_id = s.owner_id "
			"ORDER BY i.id DESC LIMIT 40"
		);
	}
	else
	{
		char szEscaped[65];
		DBManager::instance().EscapeString(szEscaped, sizeof(szEscaped), szKeyword, strlen(szKeyword));
		snprintf(query, sizeof(query),
			"SELECT i.id, i.owner_id, s.owner_name, s.shop_name, i.vnum, i.count, i.price "
			"FROM player.offline_shop_item i JOIN player.offline_shop s ON i.owner_id = s.owner_id "
			"WHERE s.shop_name LIKE '%%%s%%' OR s.owner_name LIKE '%%%s%%' "
			"ORDER BY i.id DESC LIMIT 40",
			szEscaped, szEscaped
		);
	}

	auto pMsg = DBManager::instance().DirectQuery(query);
	ch->ChatPacket(CHAT_TYPE_COMMAND, "OfflineShopClearSearch");

	if (pMsg && pMsg->Get())
	{
		MYSQL_ROW row;
		while ((row = mysql_fetch_row(pMsg->Get()->pSQLResult)))
		{
			DWORD id = (DWORD)atoi(row[0]);
			DWORD ownerId = (DWORD)atoi(row[1]);
			const char* ownerName = row[2] ? row[2] : "Bilinmeyen";
			const char* shopName = row[3] ? row[3] : "Pazar";
			DWORD vnum = (DWORD)atoi(row[4]);
			WORD count = (WORD)atoi(row[5]);
			long long price = 0;
			if (row[6]) str_to_number(price, row[6]);

			ch->ChatPacket(CHAT_TYPE_COMMAND, "OfflineShopSearchResult %u %u %s %s %u %u %lld",
				id, ownerId, ownerName, shopName, vnum, count, price);
		}
	}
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
		"SELECT id, vnum, count, price, socket0, socket1, socket2, attr_type0, attr_value0, "
		"attr_type1, attr_value1, attr_type2, attr_value2, attr_type3, attr_value3, attr_type4, attr_value4 "
		"FROM player.offline_shop_item WHERE id = %u AND owner_id = %u", dwItemId, dwOwnerPID
	);

	if (!pMsg || !pMsg->Get() || pMsg->Get()->uiNumRows == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu esya artik pazarda bulunmuyor veya satilmis.");
		return;
	}

	MYSQL_ROW row = mysql_fetch_row(pMsg->Get()->pSQLResult);
	DWORD vnum = (DWORD)atoi(row[1]);
	WORD count = (WORD)atoi(row[2]);
	long long price = 0;
	if (row[3]) str_to_number(price, row[3]);

	if (ch->GetGold() < price)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Yeterli Yang'a sahip degilsiniz! (Gereken: %lld Yang)", price);
		return;
	}

	if (ch->GetEmptyInventory(1) == -1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde yeterli bos alan yok!");
		return;
	}

	// Deduct buyer gold
	ch->PointChange(POINT_GOLD, -price);

	// Credit seller gold in DB
	DBManager::instance().DirectQuery("UPDATE player.offline_shop SET earned_gold = earned_gold + %lld WHERE owner_id = %u", price, dwOwnerPID);

	// Remove item from DB
	DBManager::instance().DirectQuery("DELETE FROM player.offline_shop_item WHERE id = %u", dwItemId);

	// Create and give item
	LPITEM pkItem = ITEM_MANAGER::instance().CreateItem(vnum, count);
	if (pkItem)
	{
		pkItem->SetSocket(0, atol(row[4]));
		pkItem->SetSocket(1, atol(row[5]));
		pkItem->SetSocket(2, atol(row[6]));

		pkItem->SetForceAttribute(0, (BYTE)atoi(row[7]), (short)atoi(row[8]));
		pkItem->SetForceAttribute(1, (BYTE)atoi(row[9]), (short)atoi(row[10]));
		pkItem->SetForceAttribute(2, (BYTE)atoi(row[11]), (short)atoi(row[12]));
		pkItem->SetForceAttribute(3, (BYTE)atoi(row[13]), (short)atoi(row[14]));
		pkItem->SetForceAttribute(4, (BYTE)atoi(row[15]), (short)atoi(row[16]));

		ch->AutoGiveItem(pkItem);
	}

	// Notify seller if online in any channel/core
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
