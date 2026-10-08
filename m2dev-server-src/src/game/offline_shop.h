#pragma once

#ifdef ENABLE_OFFLINE_SHOP

#include <vector>
#include <string>
#include "char.h"
#include "item.h"
#include "singleton.h"
#include "common/offline_shop_search.h"
#include "common/offline_shop_info.h"

struct TOfflineShopItem
{
	DWORD dwId;
	DWORD dwOwnerId;
	BYTE bPos;
	DWORD dwVnum;
	WORD wCount;
	long long llPrice;
	long alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttrs[ITEM_ATTRIBUTE_MAX_NUM];
};

struct TOfflineShop
{
	DWORD dwOwnerId;
	std::string strOwnerName;
	std::string strShopName;
	BYTE bChannel;
	long lMapIndex;
	DWORD dwDurationSec;
	long long llEarnedGold;
	DWORD dwCreatedAt;
	std::vector<TOfflineShopItem> vecItems;
};

class COfflineShopManager : public singleton<COfflineShopManager>
{
public:
	COfflineShopManager();
	virtual ~COfflineShopManager();

	void Initialize();

	// Player Shop Management
	void OpenShop(LPCHARACTER ch, const char* szShopName, const std::vector<std::pair<BYTE, long long>>& itemsToSell);
	void CloseShop(LPCHARACTER ch);
	void WithdrawGold(LPCHARACTER ch);
	void SendMyShopInfo(LPCHARACTER ch, bool force = false);
    void ReceiveInfoResult(uint32_t handle, const OfflineShopInfo::DGResult& result);

	// Cross-Channel Market Search & Buying
	void SearchShops(LPCHARACTER ch, const char* szKeyword);
	void ReceiveSearchResult(uint32_t handle, const OfflineShopSearch::DGResult& result);
	void BuyItem(LPCHARACTER ch, DWORD dwOwnerPID, DWORD dwItemId);

private:
    uint32_t m_searchSequence = 0;
    uint32_t m_infoSequence = 0;
	long long WithdrawInternal(LPCHARACTER ch);
};

#endif
