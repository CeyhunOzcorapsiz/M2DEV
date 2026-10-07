#pragma once
#ifdef ENABLE_OFFLINE_SHOP_TRANSACTIONS
#include <cstdint>
#include <string>
#include <vector>

namespace OfflineShopTransaction
{
// Internal DB-core API. SQL is supplied only by trusted server builders.
constexpr std::size_t MaxSteps = 32;
constexpr std::size_t MaxSQLBytes = 8192;
constexpr std::size_t MaxOutstanding = 128;
enum class Status : uint8_t { Invalid, NotStarted, RolledBack, Committed, Unknown };
struct Step { std::string sql; uint64_t expectedRows; };
struct Plan { uint64_t context = 0; std::vector<Step> steps; };
struct Result
{
    uint64_t context = 0;
    Status status = Status::Invalid;
    uint32_t error = 0;
    uint32_t failedStep = 0;
};
inline bool Valid(const Plan& plan)
{
    if (!plan.context || plan.steps.empty() || plan.steps.size() > MaxSteps)
        return false;
    for (const auto& step : plan.steps)
    {
        // No DDL, transaction controls, SELECT or multi-statements: these could
        // bypass row checks or implicitly commit. Builders use uppercase DML.
        if (!step.expectedRows || step.sql.size() > MaxSQLBytes ||
            step.sql.find(';') != std::string::npos || step.sql.find('\0') != std::string::npos ||
            !(step.sql.compare(0, 7, "UPDATE ") == 0 ||
              step.sql.compare(0, 7, "INSERT ") == 0 ||
              step.sql.compare(0, 7, "DELETE ") == 0))
            return false;
    }
    return true;
}

// Connection owns one session, has auto-reconnect disabled, and executes only
// one statement at a time. It must be discarded after this function returns.
template<class Connection> Result Execute(Connection& connection, const Plan& plan)
{
    Result result;
    result.context = plan.context;
    if (!Valid(plan)) return result;
    result.status = Status::NotStarted;
    if (!connection.Command("START TRANSACTION"))
    {
        result.error = connection.Error();
        return result;
    }
    for (std::size_t i = 0; i < plan.steps.size(); ++i)
    {
        const auto& step = plan.steps[i];
        if (!connection.Command(step.sql) || connection.Rows() != step.expectedRows)
        {
            result.error = connection.Error();
            result.failedStep = static_cast<uint32_t>(i);
            result.status = connection.Command("ROLLBACK") ? Status::RolledBack : Status::Unknown;
            return result;
        }
    }
    // Any failed COMMIT is uncertain. Never refund/replay on this result;
    // the caller must resolve its persistent operation journal instead.
    if (!connection.Command("COMMIT"))
    {
        result.error = connection.Error();
        result.status = Status::Unknown;
        return result;
    }
    result.status = Status::Committed;
    return result;
}
}
#endif
