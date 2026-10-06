#include "../../../m2dev-server-src/src/common/dungeon_journal.h"
#include <cstdio>
#include <cstdlib>

void check(bool value) { if (!value) std::abort(); } // Active in Release builds too.
int main()
{
    using namespace DungeonJournal;
    CGRequest request{CGHeader, sizeof(CGRequest), List, 0, 1};
    check(Valid(request));
    request.sequence=0; check(!Valid(request)); request.sequence=1;
    request.length=4; check(!Valid(request)); request.length=sizeof(request);
    request.operation=Travel; check(!Valid(request)); request.index=1; check(Valid(request));
    request.operation=3; check(!Valid(request));
    check(Evaluate(300,40,300,0,false,true,0,false)==Ready);
    check(Evaluate(39,40,300,0,false,true,0,false)==Level);
    check(Evaluate(301,40,300,0,false,true,0,false)==Level);
    check(Evaluate(300,40,300,2,false,true,0,false)==Party);
    check(Evaluate(300,40,300,1,true,true,0,false)==Party);
    check(Evaluate(300,40,300,0,false,false,0,false)==Ticket);
    check(Evaluate(300,40,300,0,false,true,UINT32_MAX,false)==Cooldown);
    check(Evaluate(300,40,300,0,false,true,0,true)==Busy);
    GCResult result{}; result.header=GCHeader; result.length=sizeof(result); result.sequence=1;
    check(Valid(result)); // Empty list is a valid explicit response.
    result.count=1; result.rows[0].index=1; result.rows[0].minimum=40; result.rows[0].maximum=300;
    check(Valid(result));
    result.rows[0].minimum=301; check(!Valid(result)); result.rows[0].minimum=40;
    result.rows[0].partyType=3; check(!Valid(result)); result.rows[0].partyType=0;
    result.rows[0].state=MapUnavailable; check(Valid(result));
    result.rows[0].state=RateLimited; check(!Valid(result)); result.rows[0].state=Ready;
    std::memset(result.rows[0].name,'x',NameBytes); check(!Valid(result));
    result.rows[0].name[NameBytes-1]=0; check(Valid(result));
    result.count=2; result.rows[1]=result.rows[0]; check(!Valid(result));
    result.count=1; result.operation=Travel; check(!Valid(result));
    result.count=0; check(Valid(result));
    result.status=9; check(!Valid(result)); result.status=Ready;
    result.count=17; check(!Valid(result)); result.count=0;
    result.length=sizeof(result)-1; check(!Valid(result));
    std::puts("CG/GC bounds, malformed data, duplicate IDs and authoritative entry rules passed.");
}
