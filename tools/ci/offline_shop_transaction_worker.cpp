// Disposable CI database only; exercises the real threaded worker/connector.
#include "db/OfflineShopTransactionWorker.h"
#include "common/item_destroy_guard.h"
#include <mysql.h>
#include <cstdlib>
#include <iostream>
#include <string>
using namespace OfflineShopTransaction;
void Require(bool value) { if (!value) { std::cerr << "transaction worker assertion failed\n"; std::exit(1); } }
void Query(MYSQL* sql, const std::string& query) { Require(mysql_query(sql, query.c_str()) == 0); }
uint64_t Scalar(MYSQL* sql, const std::string& query)
{
    Query(sql, query);
    MYSQL_RES* result = mysql_store_result(sql);
    Require(result != nullptr);
    MYSQL_ROW row = mysql_fetch_row(result);
    Require(row && row[0]);
    const auto value = std::stoull(row[0]);
    mysql_free_result(result);
    return value;
}
int main()
{
    // This executable must never target the game's player database.
    Require(std::getenv("GITHUB_ACTIONS") && std::string(std::getenv("GITHUB_ACTIONS")) == "true");
    Require(std::getenv("MYSQL_PWD") != nullptr);
    Require(mysql_library_init(0, nullptr, nullptr) == 0);
    MYSQL* sql = mysql_init(nullptr);
    Require(sql && mysql_real_connect(sql, "127.0.0.1", "root", std::getenv("MYSQL_PWD"), nullptr, 3306, nullptr, 0));
    const std::string database = "ci_offline_shop_transaction_worker";
    // CREATE fails if an existing database has this name. No existing data is dropped.
    Query(sql, "CREATE DATABASE " + database);
    Query(sql, "USE " + database);
    Query(sql, "CREATE TABLE balance (id INT PRIMARY KEY, gold BIGINT NOT NULL) ENGINE=InnoDB");
    Query(sql, "CREATE TABLE listing (id INT PRIMARY KEY) ENGINE=InnoDB");
    Query(sql, "CREATE TABLE delivery (id INT PRIMARY KEY) ENGINE=InnoDB");
    Query(sql, "INSERT INTO balance VALUES (1,100),(2,100),(3,0)");
    Query(sql, "INSERT INTO listing VALUES (10)");
    Credentials credentials{"127.0.0.1", "root", std::getenv("MYSQL_PWD"), database, "utf8mb4", 3306};
    const auto purchase = [](uint64_t context, int buyer)
    {
        return Plan{context, {{"UPDATE balance SET gold=gold-10 WHERE id=" + std::to_string(buyer) + " AND gold>=10", 1},
            {"DELETE FROM listing WHERE id=10", 1},
            {"UPDATE balance SET gold=gold+10 WHERE id=3", 1},
            {"INSERT INTO delivery VALUES (10)", 1}}};
    };
    {
        Worker first(credentials), second(credentials);
        Require(first.Submit(purchase(1, 1)) && second.Submit(purchase(2, 2)));
        first.Stop(); second.Stop();
        Result a, b;
        Require(first.Pop(a) && second.Pop(b));
        Require((a.status == Status::Committed && b.status == Status::RolledBack) ||
                (b.status == Status::Committed && a.status == Status::RolledBack));
        Require(!first.Submit(purchase(3, 1)) && !first.Pop(a));
    }
    Require(Scalar(sql, "SELECT SUM(gold) FROM balance") == 200);
    Require(Scalar(sql, "SELECT gold FROM balance WHERE id=3") == 10);
    Require(Scalar(sql, "SELECT COUNT(*) FROM listing") == 0);
    Require(Scalar(sql, "SELECT COUNT(*) FROM delivery") == 1);
    {
        Worker worker(credentials);
        // SQL error after a debit must restore it, with the original error preserved.
        Require(worker.Submit({4, {{"UPDATE balance SET gold=gold-10 WHERE id=1", 1},
                                  {"INSERT INTO missing_table VALUES (1)", 1}}}));
        worker.Stop(); Result result;
        Require(worker.Pop(result) && result.status == Status::RolledBack && result.error != 0 && result.failedStep == 1);
    }
    Require(Scalar(sql, "SELECT SUM(gold) FROM balance") == 200);
    {
        Worker worker(credentials);
        // Count pending + in-flight + unconsumed results; completion cannot bypass the cap.
        for (std::size_t i = 0; i < MaxOutstanding; ++i)
            Require(worker.Submit({100 + i, {{"UPDATE balance SET gold=gold+1 WHERE id=99", 1}}}));
        Require(!worker.Submit({999, {{"UPDATE balance SET gold=gold+1 WHERE id=99", 1}}}));
        worker.Stop(); Result result;
        std::size_t count = 0;
        while (worker.Pop(result)) { Require(result.status == Status::RolledBack); ++count; }
        Require(count == MaxOutstanding);
    }
    Query(sql, "CREATE TABLE player (id INT PRIMARY KEY,account_id INT NOT NULL) ENGINE=InnoDB");
    Query(sql, "CREATE TABLE item (id INT PRIMARY KEY,owner_id INT NOT NULL,window ENUM('INVENTORY','EQUIPMENT','SAFEBOX','MALL','DRAGON_SOUL_INVENTORY','BELT_INVENTORY')) ENGINE=InnoDB");
    Query(sql, "INSERT INTO player VALUES (1,100),(2,200)");
    Query(sql, "INSERT INTO item VALUES (10,2,'INVENTORY'),(11,100,'SAFEBOX'),(12,200,'MALL'),(13,1,'MALL'),(14,0,'INVENTORY')");
    Query(sql, ItemDestroyGuard::CachedSQL(10,1,1,""));
    Require(Scalar(sql, "SELECT COUNT(*) FROM item WHERE id=10") == 1);
    Query(sql, ItemDestroyGuard::UncachedSQL(10,1,""));
    Query(sql, ItemDestroyGuard::UncachedSQL(10,0,""));
    Require(Scalar(sql, "SELECT COUNT(*) FROM item WHERE id=10") == 1);
    Query(sql, ItemDestroyGuard::UncachedSQL(11,2,""));
    Query(sql, ItemDestroyGuard::UncachedSQL(12,1,""));
    Query(sql, ItemDestroyGuard::UncachedSQL(13,1,"")); // PID=owner isn't account ownership.
    Require(Scalar(sql, "SELECT COUNT(*) FROM item WHERE id IN (11,12,13)") == 3);
    Query(sql, ItemDestroyGuard::UncachedSQL(11,1,""));
    Query(sql, ItemDestroyGuard::UncachedSQL(12,2,""));
    Query(sql, ItemDestroyGuard::UncachedSQL(10,2,""));
    Query(sql, ItemDestroyGuard::UncachedSQL(14,0,""));
    Require(Scalar(sql, "SELECT COUNT(*) FROM item") == 1);
    Query(sql, "INSERT INTO item VALUES (15,1,'EQUIPMENT')");
    Query(sql, ItemDestroyGuard::CachedSQL(15,1,1,"")); // Old window cannot delete it.
    Require(Scalar(sql, "SELECT COUNT(*) FROM item WHERE id=15") == 1);
    Query(sql, ItemDestroyGuard::CachedSQL(15,1,2,""));
    Require(Scalar(sql, "SELECT COUNT(*) FROM item WHERE id=15") == 0);
    std::cout << "item destroy: stale owner/window, ownerless request, safebox/mall account ownership passed\n";
    Query(sql, "DROP DATABASE " + database);
    mysql_close(sql);
    mysql_library_end();
    std::cout << "real worker: two-buyer race, rollback, row guards, queue bound, shutdown passed\n";
}
