#pragma once
#include <cstdint>
// Efsun inceltme (Revizyon 07, K4/K14): one bonus line of an item is rerolled within its known
// range; a worse result keeps the old value (the attempt still uses budget). Every item has a
// refine budget, the range is shown before the attempt, and nothing is random beyond the value.
namespace AttrRefine {
#ifdef ENABLE_ATTR_REFINE
constexpr uint8_t Enabled=1;
#else
constexpr uint8_t Enabled=0;
#endif
constexpr uint16_t CGHeader=0x03C0,GCHeader=0x03C1;
constexpr uint8_t Budget=10,Lines=5;
constexpr uint32_t DustVnum=59000;
enum Action:uint8_t {Preview=1,Refine=2};
enum Status:uint8_t {Ok=0,Busy,Invalid,NoLine,NotRefinable,NoBudget,NoDust,NoYang,Changed,Kept,DatabaseError,CorruptBudget};
constexpr uint16_t DustCost(uint8_t used){return uint16_t(20+used*10);}            // 20, 30 ... 110
constexpr uint32_t YangCost(uint8_t used){return 100000u*(used+1u);}              // 100k ... 1M
// Never worse (K14): the stored value only moves up.
constexpr int16_t Apply(int16_t current,int16_t rolled){return rolled>current?rolled:current;}
#pragma pack(push,1)
struct Request {uint16_t header=CGHeader,length=sizeof(Request);uint32_t sequence=0;uint8_t action=Preview;uint16_t cell=0;uint8_t line=0;};
struct Result {uint16_t header=GCHeader,length=sizeof(Result);uint32_t sequence=0;uint8_t status=Invalid,line=0,type=0;
               int16_t current=0,min=0,max=0;uint8_t used=0,budget=Budget;uint16_t dust=0;uint32_t yang=0;};
#pragma pack(pop)
static_assert(sizeof(Request)==12 && sizeof(Result)==25,"Attribute refine wire layout");
inline bool Valid(const Request& r){return r.header==CGHeader && r.length==sizeof(r) && r.sequence && (r.action==Preview || r.action==Refine) && r.line<Lines;}
}
