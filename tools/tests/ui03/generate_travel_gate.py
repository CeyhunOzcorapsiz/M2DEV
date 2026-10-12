"""Compile the actual production travel entry point against a side-effect spy."""
from pathlib import Path
import sys
source = Path(sys.argv[1]).read_bytes().decode("latin-1")
start = source.index("uint8_t CDungeonInfoManager::WarpToDungeon(")
opening = source.index("{", start)
depth = 1
end = opening + 1
while depth:
    depth += (source[end] == "{") - (source[end] == "}")
    end += 1
body = source[start:end]
Path(sys.argv[2]).write_text(r'''#include "dungeon_journal.h"
#include <cstdlib>
using BYTE = unsigned char;
struct Character {
    bool pc = true, connected = true;
    int warps = 0, consumes = 0, cooldowns = 0;
    bool IsPC() const { return pc; }
    const void* GetDesc() const { return connected ? this : nullptr; }
    bool WarpSet(long, long) { ++warps; return true; }
    void RemoveSpecifyItem(unsigned, unsigned) { ++consumes; }
    void SetQuestFlag(const char*, int) { ++cooldowns; }
};
using LPCHARACTER = Character*;
struct TDungeonData {};
struct CDungeonInfoManager {
    TDungeonData data;
    const TDungeonData* GetDungeon(BYTE index) { return index == 1 ? &data : nullptr; }
    uint8_t WarpToDungeon(LPCHARACTER, BYTE);
};
''' + body + r'''
void check(bool value) { if (!value) std::abort(); }
int main() {
    CDungeonInfoManager manager;
    Character ch;
    check(manager.WarpToDungeon(nullptr, 1) == DungeonJournal::Busy);
    ch.pc = false; check(manager.WarpToDungeon(&ch, 1) == DungeonJournal::Busy);
    ch.pc = true; ch.connected = false;
    check(manager.WarpToDungeon(&ch, 1) == DungeonJournal::Busy);
    ch.connected = true;
    check(manager.WarpToDungeon(&ch, 0) == DungeonJournal::InvalidRequest);
    for (int i = 0; i != 100; ++i)
        check(manager.WarpToDungeon(&ch, 1) == DungeonJournal::MapUnavailable);
    check(ch.warps == 0 && ch.consumes == 0 && ch.cooldowns == 0);
}
''', encoding="utf-8")
