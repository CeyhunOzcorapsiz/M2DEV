#pragma once
#include <cctype>
#include <cstdint>
#include <unordered_map>
// SOSYAL-01 (Revizyon 10): auto-shout adverts flood chat on rival servers. The same normalized
// text from one character is accepted at most once per window; normalization ignores case,
// whitespace, digits and punctuation, so "WTS 5x item 10kk" and "wts 6x item 9kk" are one advert.
namespace ShoutGuard {
constexpr uint32_t WindowMs=120000;
inline uint64_t Fingerprint(const char* text,size_t len){
    uint64_t h=1469598103934665603ULL;
    for(size_t i=0;i<len && text[i];++i){
        const unsigned char c=static_cast<unsigned char>(text[i]);
        if(c<128 && !std::isalpha(c))continue;              // spaces, digits, punctuation
        h^=c<128?static_cast<unsigned char>(std::tolower(c)):c;
        h*=1099511628211ULL;
    }
    return h;
}
struct Last {uint64_t fingerprint=0;uint32_t at=0;};
inline bool Allow(std::unordered_map<uint32_t,Last>& table,uint32_t pid,const char* text,size_t len,uint32_t now){
    const uint64_t f=Fingerprint(text,len);
    Last& last=table[pid];
    if(last.at && last.fingerprint==f && now-last.at<WindowMs)return false;
    last.fingerprint=f;last.at=now;
    if(table.size()>20000){ // forget idle entries so the table stays small
        for(auto it=table.begin();it!=table.end();)if(now-it->second.at>=WindowMs)it=table.erase(it);else ++it;
    }
    return true;
}
inline bool Allow(uint32_t pid,const char* text,size_t len,uint32_t now){
    static std::unordered_map<uint32_t,Last> table;
    return Allow(table,pid,text,len,now);
}
}
