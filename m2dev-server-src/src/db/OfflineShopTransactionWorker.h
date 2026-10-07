#pragma once
#ifdef ENABLE_OFFLINE_SHOP_TRANSACTIONS
#include "common/offline_shop_transaction.h"
#include <condition_variable>
#include <mutex>
#include <queue>
#include <thread>

namespace OfflineShopTransaction
{
struct Credentials
{
    std::string host, user, password, database, charset;
    uint16_t port = 3306;
};
// Not constructed by the production server yet. Integration requires InnoDB,
// a durable operation journal and player/item cache fencing first.
class Worker
{
public:
    explicit Worker(Credentials credentials);
    ~Worker();
    Worker(const Worker&) = delete;
    Worker& operator=(const Worker&) = delete;
    bool Submit(Plan plan);
    bool Pop(Result& result);
    void Stop(); // Reject new work; drain accepted work, retain its results.
private:
    void Run();
    Credentials credentials_;
    std::mutex mutex_;
    std::condition_variable wake_;
    std::queue<Plan> pending_;
    std::queue<Result> completed_;
    std::size_t outstanding_ = 0;
    bool stopping_ = false;
    std::thread thread_;
};
}
#endif
