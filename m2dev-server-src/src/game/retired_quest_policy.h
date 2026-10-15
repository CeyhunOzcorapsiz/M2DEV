#pragma once

#include <string>
#include "retired_content_policy.h"

namespace quest
{
inline bool IsRetiredLegacyQuest(const std::string& name)
{
    return name == "marriage_manage" || RetiredContent::QuestName(name);
}

// Also applied at execution time: removing locale_list entries alone does not
// stop handlers left in a previously deployed object/ directory.
inline bool IsRetiredBiologistQuest(const std::string& name)
{
#ifdef ENABLE_BIOLOGIST_SYSTEM
    const char* const retired[] = {
        "collect_quest_lv30", "collect_quest_lv40", "collect_quest_lv50",
        "collect_quest_lv60", "collect_quest_lv70", "collect_quest_lv80",
        "collect_quest_lv85", "collect_quest_lv90", "collect_quest_lv92",
        "collect_quest_lv94", "collect_quest_reset", "check_collect_reward"
    };
    for (const char* candidate : retired)
        if (name == candidate)
            return true;
#else
    (void)name;
#endif
    return false;
}
}
