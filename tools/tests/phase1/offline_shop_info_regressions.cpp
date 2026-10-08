#include <cstdlib>
#include "../../../m2dev-server-src/src/common/offline_shop_info.h"
void check(bool value) { if (!value) std::abort(); }
int main()
{
    using namespace OfflineShopInfo;
    check(Remaining(1000,30,1029)==1 && Remaining(1000,30,1030)==0);
    check(Remaining(UINT32_MAX,30,UINT32_MAX)==30);
    check(Remaining(1000,-1,900)==0 && Remaining(1000,0,900)==0);
    Snapshot data{};
    check(Valid(data));
    data.earnedGold = INT64_MAX; check(Valid(data));
    data.remaining = 1; check(!Valid(data)); data.remaining = 0;
    data.count = 1; check(!Valid(data)); data.hasShop = 1;
    data.rows[0] = {1,11299,1,2000000000}; check(Valid(data));
    data.count = MaxRows;
    for (unsigned i=0; i<MaxRows; ++i) data.rows[i] = {i+1,11299,1,2000000000};
    check(Valid(data));
    ++data.count; check(!Valid(data)); data.count = 1;
    data.rows[0].price = -1; check(!Valid(data)); data.rows[0].price = 1;
    data.shopName[32] = 'x'; check(!Valid(data)); data.shopName[32] = 0;
    data.status = DatabaseError; check(!Valid(data)); data.count = 0; check(Valid(data));
    data.status = 255; check(!Valid(data));
}
