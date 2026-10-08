#include "OfflineShopTransactionWorker.h"
#ifdef ENABLE_OFFLINE_SHOP_TRANSACTIONS
#include <mysql.h>
#include <memory>
#include <utility>

namespace OfflineShopTransaction
{
namespace
{
struct Connection
{
    MYSQL* sql = nullptr;
    ~Connection() { if (sql) mysql_close(sql); }
    uint32_t Error() const { return sql ? mysql_errno(sql) : 0; }
    uint64_t Rows() const { return static_cast<uint64_t>(mysql_affected_rows(sql)); }
    bool Command(const std::string& statement)
    {
        if (mysql_real_query(sql, statement.data(), static_cast<unsigned long>(statement.size())))
            return false;
        // CLIENT_MULTI_STATEMENTS is never enabled. No result sets are allowed.
        if (mysql_field_count(sql))
        {
            if (auto* result = mysql_store_result(sql)) mysql_free_result(result);
            return false;
        }
        return true;
    }
    bool Open(const Credentials& credentials)
    {
        sql = mysql_init(nullptr);
        if (!sql) return false;
        my_bool reconnect = false;
        unsigned int connectTimeout = 3, ioTimeout = 5;
        if (mysql_options(sql, MYSQL_OPT_RECONNECT, &reconnect) ||
            mysql_options(sql, MYSQL_OPT_CONNECT_TIMEOUT, &connectTimeout) ||
            mysql_options(sql, MYSQL_OPT_READ_TIMEOUT, &ioTimeout) ||
            mysql_options(sql, MYSQL_OPT_WRITE_TIMEOUT, &ioTimeout) ||
            (!credentials.charset.empty() && mysql_options(sql, MYSQL_SET_CHARSET_NAME, credentials.charset.c_str())))
            return false;
        return mysql_real_connect(sql, credentials.host.c_str(), credentials.user.c_str(),
            credentials.password.c_str(), credentials.database.c_str(), credentials.port, nullptr, 0) != nullptr;
    }
};
}
Worker::Worker(Credentials credentials) : credentials_(std::move(credentials)), thread_([this] { Run(); }) {}
Worker::~Worker() { Stop(); }
bool Worker::Submit(Plan plan)
{
    if (!Valid(plan)) return false;
    std::lock_guard<std::mutex> lock(mutex_);
    if (stopping_ || outstanding_ >= MaxOutstanding) return false;
    pending_.push(std::move(plan));
    ++outstanding_;
    wake_.notify_one();
    return true;
}
bool Worker::Pop(Result& result)
{
    std::lock_guard<std::mutex> lock(mutex_);
    if (completed_.empty()) return false;
    result = completed_.front();
    completed_.pop();
    --outstanding_;
    return true;
}
void Worker::Stop()
{
    {
        std::lock_guard<std::mutex> lock(mutex_);
        stopping_ = true;
    }
    wake_.notify_all();
    if (thread_.joinable()) thread_.join();
}
void Worker::Run()
{
    const bool threadReady = mysql_thread_init() == 0;
    for (;;)
    {
        Plan plan;
        {
            std::unique_lock<std::mutex> lock(mutex_);
            wake_.wait(lock, [this] { return stopping_ || !pending_.empty(); });
            if (pending_.empty()) break;
            plan = std::move(pending_.front());
            pending_.pop();
        }
        Result result;
        result.context = plan.context;
        result.status = Status::NotStarted;
        {
            // A fresh connection per operation prevents a failed rollback or
            // lost COMMIT from leaking session state into the next operation.
            Connection connection;
            if (threadReady && connection.Open(credentials_)) result = Execute(connection, plan);
            else result.error = connection.Error();
        }
        std::lock_guard<std::mutex> lock(mutex_);
        completed_.push(result);
    }
    if (threadReady) mysql_thread_end();
}
}
#endif
