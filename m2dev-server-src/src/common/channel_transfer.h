#pragma once
#include <cstdint>
namespace channel_transfer {
constexpr uint16_t CGHeader=0x0310, GCHeader=0x0311;
constexpr uint16_t EditorHeader=0x0312;
constexpr uint8_t MaxChannel=32;
enum Status : uint8_t { Accepted, InvalidTarget, CurrentChannel, Busy, PrivateMap, Party, Combat, Offline };
#pragma pack(push,1)
struct Request { uint16_t header=CGHeader, length=sizeof(Request); uint32_t id=0; uint8_t channel=0; };
struct Result { uint16_t header=GCHeader, length=sizeof(Result); uint32_t id=0; uint8_t channel=0,status=Busy; };
struct Editor { uint16_t header=EditorHeader,length=sizeof(Editor); uint8_t active=0; };
#pragma pack(pop)
static_assert(sizeof(Request)==9 && sizeof(Result)==10,"Channel transfer framing mismatch");
static_assert(sizeof(Editor)==5,"Shop editor framing mismatch");
inline bool Valid(const Editor& p) { return p.header==EditorHeader && p.length==sizeof(p) && p.active<=1; }
inline bool Valid(const Request& p) { return p.header==CGHeader && p.length==sizeof(p) && p.id && p.channel && p.channel<=MaxChannel; }
inline bool Valid(const Result& p) { return p.header==GCHeader && p.length==sizeof(p) && p.id && p.channel && p.channel<=MaxChannel && p.status<=Offline; }
}
