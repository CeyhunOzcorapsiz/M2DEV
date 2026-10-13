// Production inventory_sort.h: every item placed, no overlap/page crossing, deterministic, fallback on fragmentation.
#include <cstdio>
#include <cstdlib>
#include <set>
#include "common/inventory_sort.h"
using namespace inventory_sort;
#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#x);std::exit(1);}}while(0)
static Entry Make(uint32_t id,uint8_t size,uint8_t type,uint32_t vnum,uint32_t count=1){
    Entry e;e.id=id;e.size=size;e.type=type;e.category=Category(type);e.vnum=vnum;e.count=count;return e;
}
static void Valid(const std::vector<Entry>& items,const std::vector<uint16_t>& cells){
    CHECK(cells.size()==items.size());
    std::vector<uint8_t> used(inventory_layout::Capacity,0);
    for(size_t i=0;i<items.size();++i){
        CHECK(inventory_layout::Fits(cells[i],items[i].size));
        for(uint8_t k=0;k<items[i].size;++k){auto c=cells[i]+k*inventory_layout::Columns;CHECK(!used[c]);used[c]=1;}
    }
}
int main(){
    std::vector<uint16_t> cells;
    CHECK(Plan({},cells) && cells.empty());
    // Grouping: equipment before materials before consumables; same vnum stays together.
    std::vector<Entry> mixed={Make(1,1,3,27001,5),Make(2,2,1,10),Make(3,1,5,30001),Make(4,1,3,27001,9),Make(5,3,2,11200)};
    CHECK(Plan(mixed,cells));Valid(mixed,cells);
    CHECK(cells[1]<cells[2] && cells[4]<cells[2]);          // weapon/armor before material
    CHECK(cells[2]<cells[0] && cells[2]<cells[3]);          // material before potions
    CHECK(cells[3]<cells[0]);                               // larger stack of the same potion first
    std::vector<uint16_t> again;CHECK(Plan(mixed,again) && again==cells);
    // Fragmentation: small items first would strand rows; tallest-first fallback must still place all.
    std::vector<Entry> frag;uint32_t id=100;
    const unsigned pages=inventory_layout::PageCount;
    for(unsigned p=0;p<pages;++p){
        for(int i=0;i<14;++i)frag.push_back(Make(id++,3,5,30000+id));
        frag.push_back(Make(id++,1,1,10));frag.push_back(Make(id++,1,1,10));frag.push_back(Make(id++,1,1,10));
    }
    std::vector<Entry> grouped(frag);std::vector<uint16_t> tmp;
    std::sort(grouped.begin(),grouped.end(),[](const Entry& a,const Entry& b){return std::make_tuple(a.category,a.type,a.vnum,a.id)<std::make_tuple(b.category,b.type,b.vnum,b.id);});
    CHECK(!Place(grouped,tmp));                             // first strategy alone would fail here
    CHECK(Plan(frag,cells));Valid(frag,cells);
    // Overfull: refused, never partially placed.
    std::vector<Entry> full;
    for(unsigned c=0;c<inventory_layout::Capacity;++c)full.push_back(Make(1000+c,1,5,30001));
    CHECK(Plan(full,cells));Valid(full,cells);
    full.push_back(Make(9999,1,5,30001));
    CHECK(!Plan(full,cells));
    // Wire packet.
    Request r;CHECK(!Valid(r));r.sequence=1;CHECK(Valid(r));r.length=9;CHECK(!Valid(r));
    std::puts("inventory sort: grouping, determinism, fragmentation fallback, page bounds, overfull refusal passed");
    return 0;
}
