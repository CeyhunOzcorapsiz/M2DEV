#pragma once
#include <algorithm>
#include <cstdint>
#include <tuple>
#include <vector>
#include "inventory_layout.h"
// Pure, deterministic inventory packing. No game state: unit-tested on its own.
namespace inventory_sort {
constexpr uint16_t CGHeader=0x0350;
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==8,"Inventory sort wire layout");
inline bool Valid(const Request& r){return r.header==CGHeader && r.length==sizeof(r) && r.sequence;}

struct Entry {uint32_t id=0;uint16_t cell=0;uint8_t size=1;uint8_t category=0;uint8_t type=0,subtype=0;uint32_t vnum=0;uint32_t count=0;};
// Category order shown to players: equipment, upgrade/material, consumables, everything else.
inline uint8_t Category(uint8_t type){
    switch(type){
        case 1: case 2: case 25: case 28: case 33: case 34: return 0;   // weapon, armor, hair, costume, ring, belt
        case 5: case 10: case 14: case 12: case 13: case 24: return 1;  // material, metin, resource, fish, rod, pick
        case 3: case 4: case 17: case 22: case 27: return 2;            // use, autouse, skillbook, skillforget, blend
        case 20: case 21: case 23: case 8: return 3;                    // treasure box/key, giftbox, lottery
        default: return 4;                                              // quest, unique, polymorph and the rest
    }
}
inline bool Fits(const std::vector<uint8_t>& used,uint16_t cell,uint8_t size){
    if(!inventory_layout::Fits(cell,size))return false;
    for(uint8_t i=0;i<size;++i)if(used[cell+i*inventory_layout::Columns])return false;
    return true;
}
inline void Mark(std::vector<uint8_t>& used,uint16_t cell,uint8_t size){
    for(uint8_t i=0;i<size;++i)used[cell+i*inventory_layout::Columns]=1;
}
// First-fit in the given order. Returns false (and leaves `cells` unspecified) if anything cannot be placed.
inline bool Place(const std::vector<Entry>& order,std::vector<uint16_t>& cells,uint16_t capacity=inventory_layout::Capacity){
    std::vector<uint8_t> used(capacity,0);cells.assign(order.size(),0);
    for(size_t i=0;i<order.size();++i){
        bool placed=false;
        for(uint16_t cell=0;cell<capacity && !placed;++cell)
            if(Fits(used,cell,order[i].size)){Mark(used,cell,order[i].size);cells[i]=cell;placed=true;}
        if(!placed)return false;
    }
    return true;
}
// Grouped order first; if fragmentation prevents it, tallest-first in the same grouping.
// On success `out[i]` is the new anchor cell for items[i]. Never drops an item.
inline bool Plan(const std::vector<Entry>& items,std::vector<uint16_t>& out){
    std::vector<size_t> index(items.size());
    for(size_t i=0;i<index.size();++i)index[i]=i;
    auto key=[&](size_t i){const auto& e=items[i];return std::make_tuple(e.category,e.type,e.subtype,e.vnum,~e.count,e.id);};
    for(int attempt=0;attempt<2;++attempt){
        std::sort(index.begin(),index.end(),[&](size_t a,size_t b){
            if(attempt==1 && items[a].size!=items[b].size)return items[a].size>items[b].size;
            return key(a)<key(b);
        });
        std::vector<Entry> order;order.reserve(index.size());
        for(auto i:index)order.push_back(items[i]);
        std::vector<uint16_t> cells;
        if(Place(order,cells)){
            out.assign(items.size(),0);
            for(size_t k=0;k<index.size();++k)out[index[k]]=cells[k];
            return true;
        }
    }
    return false;
}
}
