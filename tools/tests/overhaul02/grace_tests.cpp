#include "game/reconnect_grace.h"
#include <cstdlib>
#define CHECK(v) do { if (!(v)) std::abort(); } while(false)
int main() {
    reconnect_grace::Registry registry;
    registry.Remember({10,20,30,40001,111,222,0},100);
    CHECK(!registry.Find(11,20,101)); // account ownership, not client-supplied PID alone
    CHECK(!registry.Find(10,21,101));
    auto record=registry.Find(10,20,101);
    CHECK(record && record->x==111 && record->y==222 && record->instance==30);
    CHECK(registry.Remaining(30,120)==70);
    registry.Consume(20); CHECK(!registry.Find(10,20,121)); // one restore
    registry.Remember({10,20,30,40001,111,222,0},100);
    CHECK(!registry.Find(10,20,190)); // exact expiry boundary
    registry.Remember({10,20,30,40001,111,222,0},200);
    registry.Destroy(30);
    registry.Remember({11,21,31,40001,333,444,0},201); // recycled map, new instance
    CHECK(!registry.Find(10,20,202));
    CHECK(registry.Find(11,21,202)->instance==31);
    for (uint32_t i=1;i<=4100;++i) registry.Remember({10,100+i,40,40002,1,2,0},300);
    CHECK(!registry.Find(10,4200,301));
    registry.Remember({10,4200,40,40002,1,2,0},391);
    CHECK(registry.Find(10,4200,392)); // expired entries release memory
}
