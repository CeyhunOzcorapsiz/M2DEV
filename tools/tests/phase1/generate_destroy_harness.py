"""Compile the actual production ITEM_DESTROY handler with isolated cache/SQL adapters."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
source = (ROOT / "m2dev-server-src/src/db/ClientManager.cpp").read_text(encoding="utf-8")
start = source.index("void CClientManager::QUERY_ITEM_DESTROY(")
brace = source.index("{", start)
depth = 1
end = brace + 1
while depth:
    depth += (source[end] == "{") - (source[end] == "}")
    end += 1
handler = source[start:end]
header = (ROOT / "m2dev-server-src/src/common/item_destroy_guard.h").as_posix()
prefix = r'''
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
using DWORD = uint32_t;
constexpr int QID_ITEM_DESTROY = 1;
int g_log = 0;
void sys_log(int, const char*, ...) {}
void sys_err(const char*, ...) {}
const char* GetTablePostfix() { return ""; }
struct CPeer { DWORD GetHandle() { return 5; } };
struct Data { uint32_t owner = 0; uint8_t window = 1; };
struct CItemCache { Data data; Data* Get() { return &data; } };
struct CDBManager {
    std::vector<std::string> queries;
    static CDBManager& instance() { static CDBManager self; return self; }
    void AsyncQuery(const char* query) { queries.push_back(query); }
    void ReturnQuery(const char* query, int, DWORD, void*) { queries.push_back(query); }
};
struct CClientManager {
    CItemCache* cache = nullptr;
    bool deleted = false;
    CItemCache* GetItemCache(DWORD) { return cache; }
    bool DeleteItemCache(DWORD) { deleted = true; return true; }
    void QUERY_ITEM_DESTROY(CPeer*, const char*);
};
void Require(bool ok) { if (!ok) { std::cerr << "item destroy regression failed\n"; std::exit(1); } }
'''
suffix = r'''
int main() {
    CPeer peer;
    uint32_t request[2] = {42, 1};
    CClientManager manager; CItemCache cache;
    manager.cache = &cache; cache.data.owner = 2;
    manager.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(request));
    Require(!manager.deleted && CDBManager::instance().queries.empty());
    request[1] = 0;
    manager.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(request));
    Require(!manager.deleted && CDBManager::instance().queries.empty());
    request[1] = 2;
    manager.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(request));
    Require(manager.deleted && CDBManager::instance().queries.empty());
    manager.deleted = false; cache.data.window = 3;
    manager.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(request));
    Require(!manager.deleted && CDBManager::instance().queries.empty());
    manager.cache = nullptr;
    manager.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(request));
    Require(CDBManager::instance().queries.back() == ItemDestroyGuard::UncachedSQL(42,2,""));
    request[1] = 0;
    manager.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(request));
    Require(CDBManager::instance().queries.back() == "DELETE FROM item WHERE id=42 AND owner_id=0");
    request[0] = 0;
    auto size = CDBManager::instance().queries.size();
    manager.QUERY_ITEM_DESTROY(&peer,reinterpret_cast<const char*>(request));
    Require(CDBManager::instance().queries.size() == size);
    Require(ItemDestroyGuard::CachedSQL(42,2,1,"_test").find("owner_id=2 AND window=1") != std::string::npos);
    Require(ItemDestroyGuard::CachedSQL(42,2,0,"").empty());
    Require(ItemDestroyGuard::UncachedSQL(42,2,";DROP").empty());
    std::cout << "actual destroy handler ownership/cache fallback passed\n";
}
'''
Path(sys.argv[1]).write_text(f'#include "{header}"\n' + prefix + handler + suffix, encoding="utf-8")
