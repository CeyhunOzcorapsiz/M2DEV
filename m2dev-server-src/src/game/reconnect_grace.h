#pragma once
#include <algorithm>
#include <cstdint>
#include <map>

namespace reconnect_grace {
constexpr int64_t Seconds = 90;
struct Record {
    uint32_t account, pid, instance;
    int32_t map, x, y;
    int64_t expires;
};
class Registry {
    std::map<uint32_t, Record> records;
public:
    void Remember(Record record, int64_t now) {
        // Bound memory. Expired entries cannot block legitimate reconnect forever.
        for (auto it=records.begin(); it!=records.end();) {
            if (it->second.expires <= now) it=records.erase(it); else ++it;
        }
        if (!record.account || !record.pid || !record.instance || record.map < 10000) return;
        if (records.size() >= 4096 && !records.count(record.pid)) return;
        record.expires = now + Seconds;
        records[record.pid] = record;
    }
    const Record* Find(uint32_t account, uint32_t pid, int64_t now) {
        auto it=records.find(pid);
        if (it==records.end()) return nullptr;
        if (it->second.expires <= now) { records.erase(it); return nullptr; }
        return it->second.account==account ? &it->second : nullptr;
    }
    void Consume(uint32_t pid) { records.erase(pid); }
    void Destroy(uint32_t instance) {
        for (auto it=records.begin(); it!=records.end();) {
            if (it->second.instance==instance) it=records.erase(it); else ++it;
        }
    }
    int Remaining(uint32_t instance, int64_t now) const {
        int64_t latest=now;
        for (const auto& entry: records)
            if (entry.second.instance==instance) latest=std::max(latest, entry.second.expires);
        return int(std::clamp<int64_t>(latest-now, 0, Seconds));
    }
};
}
