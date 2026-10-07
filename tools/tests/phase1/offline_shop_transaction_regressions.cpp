#ifdef ENABLE_OFFLINE_SHOP_TRANSACTIONS
#include "../../../m2dev-server-src/src/common/offline_shop_transaction.h"
#include <cstdlib>
#include <iostream>
#include <limits>
using namespace OfflineShopTransaction;
void Require(bool value) { if (!value) { std::cerr << "transaction regression failed\n"; std::exit(1); } }
struct FakeConnection
{
    std::vector<std::string> calls;
    std::string fail;
    uint64_t rows = 1;
    bool rollbackFails = false;
    bool Command(const std::string& sql)
    {
        calls.push_back(sql);
        return sql != fail && !(rollbackFails && sql == "ROLLBACK");
    }
    uint64_t Rows() const { return rows; }
    uint32_t Error() const { return !calls.empty() && calls.back() == fail ? 2013 : 0; }
};
int main()
{
    Plan plan{42, {{"UPDATE player SET gold=gold-10 WHERE id=1 AND gold>=10", 1},
                   {"DELETE FROM listing WHERE id=2", 1},
                   {"UPDATE shop SET earned_gold=earned_gold+10 WHERE owner_id=3", 1}}};
    FakeConnection connection;
    auto result = Execute(connection, plan);
    Require(result.context == 42 && result.status == Status::Committed && connection.calls.size() == 5);
    Require(connection.calls.front() == "START TRANSACTION" && connection.calls.back() == "COMMIT");
    for (std::size_t i = 0; i < plan.steps.size(); ++i)
    {
        FakeConnection failing;
        failing.fail = plan.steps[i].sql;
        result = Execute(failing, plan);
        Require(result.status == Status::RolledBack && result.error == 2013 && result.failedStep == i);
        Require(failing.calls.size() == i + 3 && failing.calls.back() == "ROLLBACK");
    }
    for (uint64_t rows : {uint64_t(0), uint64_t(2), uint64_t(1) << 32, std::numeric_limits<uint64_t>::max()})
    {
        FakeConnection mismatch;
        mismatch.rows = rows;
        result = Execute(mismatch, plan);
        Require(result.status == Status::RolledBack && mismatch.calls.size() == 3);
    }
    FakeConnection rollbackLost;
    rollbackLost.rows = 0;
    rollbackLost.rollbackFails = true;
    Require(Execute(rollbackLost, plan).status == Status::Unknown);
    FakeConnection commitLost;
    commitLost.fail = "COMMIT";
    Require(Execute(commitLost, plan).status == Status::Unknown);
    Require(commitLost.calls.size() == 5 && commitLost.calls.back() == "COMMIT");
    FakeConnection beginLost;
    beginLost.fail = "START TRANSACTION";
    Require(Execute(beginLost, plan).status == Status::NotStarted && beginLost.calls.size() == 1);
    auto invalid = plan;
    invalid.context = 0;
    Require(!Valid(invalid));
    invalid = plan; invalid.steps.clear(); Require(!Valid(invalid));
    invalid = plan; invalid.steps.resize(MaxSteps + 1, plan.steps.front()); Require(!Valid(invalid));
    for (const std::string& sql : std::vector<std::string>{"ALTER TABLE player ENGINE=InnoDB", "COMMIT", "SELECT 1", "UPDATE x SET y=1; COMMIT", std::string("UPDATE x\0 SET y=1", 17), std::string(MaxSQLBytes + 1, 'a')})
    {
        invalid = plan; invalid.steps[0].sql = sql;
        FakeConnection untouched;
        Require(Execute(untouched, invalid).status == Status::Invalid && untouched.calls.empty());
    }
    invalid = plan; invalid.steps[0].expectedRows = 0; Require(!Valid(invalid));
    std::cout << "transaction rollback/commit uncertainty/row bounds passed\n";
}
#else
int main() { return 0; }
#endif
