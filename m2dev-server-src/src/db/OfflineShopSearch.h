#pragma once
#ifdef ENABLE_OFFLINE_SHOP
#include "common/offline_shop_search.h"
#include "common/offline_shop_info.h"
#include "libsql/AsyncSQL.h"
class CPeer;
namespace OfflineShopDB
{
void MyInfo(CPeer* peer, uint32_t handle, const OfflineShopInfo::GDRequest& request);
void InfoResult(CPeer* peer, SQLMsg* message);
void Search(CPeer* peer, uint32_t handle, const OfflineShopSearch::GDRequest& request);
void Result(CPeer* peer, SQLMsg* message);
}
#endif
