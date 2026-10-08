#include "../../../m2dev-server-src/src/common/offline_shop_search.h"
#include <iostream>
#include <string>

#define CHECK(condition) do { if (!(condition)) { std::cerr << "Failed: " #condition << '\n'; return 1; } } while (false)

int main()
{
    using namespace OfflineShopSearch;
    CHECK(ParseVnum("11299") == 11299);
    CHECK(ParseVnum("00011299") == 11299);
    CHECK(ParseVnum("4294967295") == UINT32_MAX);
    CHECK(ParseVnum("4294967296") == 0);
    CHECK(ParseVnum("99999999999999999999999999999999") == 0);
    CHECK(ParseVnum("11299sword") == 0);
    CHECK(ParseVnum("sword11299") == 0);
    CHECK(ParseVnum("-11299") == 0);
    CHECK(ParseVnum("+11299") == 0);
    CHECK(ParseVnum("11299 OR 1=1") == 0);
    CHECK(ParseVnum("") == 0);
    CHECK(ParseVnum(nullptr) == 0);
    char unterminated[KeywordBytes];
    std::memset(unterminated, '0', sizeof(unterminated));
    CHECK(ParseVnum(unterminated) == 0);

    CHECK(IsActive(1000, 30, 1029));
    CHECK(!IsActive(1000, 30, 1030));
    CHECK(!IsActive(1000, 30, 1031));
    CHECK(!IsActive(1000, 0, 999));
    CHECK(IsActive(UINT32_MAX - 10, 20, UINT32_MAX));
    CHECK(!IsActive(UINT32_MAX - 10, 20, uint64_t(UINT32_MAX) + 10));
    CHECK(std::string(ActiveSQL).find("CAST(s.created_at AS UNSIGNED)") != std::string::npos);
    CHECK(std::string(ActiveSQL).find("s.duration_sec > 0") != std::string::npos);
    CHECK(std::string(ActiveSQL).find("> UNIX_TIMESTAMP()") != std::string::npos);

    CGRequest request{};
    CHECK(sizeof(request.keyword) >= 32 * 4 + 1); // 32 UTF-8 characters plus NUL
    DGResult result{};
    CHECK(result.count == 0 && result.status == Success);
    CHECK(sizeof(GCResult) < UINT16_MAX);
    CHECK(MaxRows == sizeof(result.rows) / sizeof(result.rows[0]));
    std::cout << "Offline shop vnum/expiry/wire regressions passed\n";
}
