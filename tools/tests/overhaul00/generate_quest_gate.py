"""Compile the real pre-Lua execution gates, including event-flag interactions."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
source = (root / 'm2dev-server-src/src/game/questmanager.cpp').read_text(encoding='utf-8')
start = source.index('bool CQuestManager::ExecuteQuestScript(PC& pc, const string& quest_name,')
body = source.index('{', start) + 1
end = source.index('QuestState qs =', body)
gate = source[body:end]
header = (root / 'm2dev-server-src/src/game/retired_quest_policy.h').as_posix()
harness = r'''
#include <string>
#include <map>
#include <iostream>
#include "HEADER"
using namespace std;
using quest::IsRetiredBiologistQuest;
using quest::IsRetiredLegacyQuest;
bool test_server = false;
template<class... T> void sys_log(T...) {}
struct CQuestManager {
    map<string, int> flags;
    static CQuestManager& instance() { static CQuestManager value; return value; }
    bool IsEventFlagSet(const string& name) { return flags.count(name) != 0; }
    int GetEventFlag(const string& name) { return flags.at(name); }
};
bool ReachesLua(const string& quest_name) {
GATE
    return true;
}
int main() {
#ifdef ENABLE_BIOLOGIST_SYSTEM
    const bool legacyAllowed = false;
#else
    const bool legacyAllowed = true;
#endif
    const char* retired[] = {"collect_quest_lv30", "collect_quest_lv40", "collect_quest_lv50",
        "collect_quest_lv60", "collect_quest_lv70", "collect_quest_lv80", "collect_quest_lv85",
        "collect_quest_lv90", "collect_quest_lv92", "collect_quest_lv94",
        "collect_quest_reset", "check_collect_reward"};
    auto& flags = CQuestManager::instance().flags;
    for (const int enabled : {0, 1}) {
        flags.clear();
        flags["quest_marriage_manage_enabled"] = enabled;
        flags["quests_global_enabled"] = 1;
        if (ReachesLua("marriage_manage")) return 6;
    }
    for (const auto* name : retired) {
        flags.clear();
        if (ReachesLua(name) != legacyAllowed) return 1;
        flags[string("quest_") + name + "_enabled"] = 1;
        flags["quests_global_enabled"] = 1;
        if (ReachesLua(name) != legacyAllowed) return 2;
        flags[string("quest_") + name + "_enabled"] = 0;
        if (ReachesLua(name)) return 3;
    }
    for (const auto* name : {"collect_herb_lv10", "main_quest_lv30", "biologist",
                            "collect_quest_lv300", "check_collect_reward_extra"}) {
        flags.clear();
        if (!ReachesLua(name)) return 4;
        flags["quests_global_enabled"] = 0;
        if (ReachesLua(name)) return 5;
    }
    cout << "Actual pre-Lua gate: retired names, explicit re-enable, normal quests and flag modes passed\n";
}
'''.replace('HEADER', header).replace('GATE', gate)
Path(sys.argv[1]).write_text(harness, encoding='utf-8')
