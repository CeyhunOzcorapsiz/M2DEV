#pragma once
#include <algorithm>
#include <cstdint>
#include <vector>
// Pazar Aynası+ fiyat geçmişi (Revizyon 10, K21 §5): every completed offline shop sale writes
// (vnum, count, price, time); a request returns per-day median unit price and volume for 7 or 30
// days. Medians, not averages, so a single troll listing cannot move the shown price.
namespace MarketHistory {
#ifdef ENABLE_MARKET_HISTORY
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x03B0,GCHeader=0x03B1;
constexpr uint8_t MaxDays=30;
constexpr uint32_t RowLimit=5000,RequestCooldownMs=1000;
struct Sale {uint8_t daysAgo=0;int64_t unitPrice=0;};
struct Day {uint8_t daysAgo=0;uint16_t volume=0;int64_t median=0;};
// Lower median of the unit prices of each day; days without sales are omitted.
inline std::vector<Day> Summarize(std::vector<Sale> sales,uint8_t days){
    std::vector<Day> out;
    std::sort(sales.begin(),sales.end(),[](const Sale& a,const Sale& b){return a.daysAgo!=b.daysAgo?a.daysAgo<b.daysAgo:a.unitPrice<b.unitPrice;});
    for(size_t i=0;i<sales.size();){
        size_t j=i;while(j<sales.size() && sales[j].daysAgo==sales[i].daysAgo)++j;
        if(sales[i].daysAgo<days && sales[i].unitPrice>0){
            Day d;d.daysAgo=sales[i].daysAgo;d.volume=uint16_t(std::min<size_t>(j-i,65535));d.median=sales[i+(j-i-1)/2].unitPrice;
            out.push_back(d);
        }
        i=j;
    }
    return out;
}
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint32_t vnum=0;uint8_t days=7;};
struct Entry {uint8_t daysAgo=0;uint16_t volume=0;int64_t median=0;};
struct Result {uint16_t header=GCHeader,length=sizeof(Result);uint32_t sequence=0;uint32_t vnum=0;uint8_t days=0,count=0;Entry entries[MaxDays];};
#pragma pack(pop)
static_assert(sizeof(Request)==13 && sizeof(Entry)==11 && sizeof(Result)==14+MaxDays*11,"Market history wire layout");
inline bool Valid(const Request& r){return r.header==CGHeader && r.length==sizeof(r) && r.sequence && r.vnum && (r.days==7 || r.days==30);}
}
