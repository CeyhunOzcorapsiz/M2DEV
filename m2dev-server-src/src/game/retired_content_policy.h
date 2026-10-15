#pragma once
#include <cstdint>
#include <string_view>

// U03 / PR #81 follow-up: stop NEW legacy production, preserve owned item loading.
// These are tombstones, not a feature toggle or permission to reuse the vnums.
namespace RetiredContent {
struct ItemRange { uint32_t first, last; };
inline constexpr ItemRange Items[] = {
    {30265, 30269}, // Olympic medal pieces
    {30315, 30318}, // Ramadan quest inputs
    {30321, 30323}, // Halloween quest inputs
    {38051, 38051}, // Empty Royal Tiger Crystal after its retired mounts are removed
    {38054, 38054}, // Assassin box
    {38056, 38057}, // Christmas / Knut boxes
    {50010, 50010}, // Christmas sock
    {50130, 50130}, // Olympic box
    {50132, 50137}, // Mystery boxes
    {50150, 50156}, // Mystery keys
    {50160, 50183}, // Easter / Ramadan items
    {50215, 50216}, // Halloween box / Christmas nog
    {52061, 52090}, // Retired Christmas mounts
    {71124, 71128}, // Mystery mounts
    {71131, 71134}, // Ramadan mounts
    {71137, 71142}, // Mystery mounts
    {71144, 71144}, // Christmas gift
    {71146, 71147}, // Valentine gifts
    {71150, 71150}, // Easter gift
    {71161, 71161}, // Halloween / Ramadan mount
    {71164, 71166}, // Christmas mounts
    {74020, 74020}, // Halloween hair
    {74270, 74270}, // Halloween hair
    {74520, 74520}, // Halloween hair
    {74770, 74770}, // Halloween hair
    {75020, 75020}, // Halloween hair
    {75220, 75220}, // Halloween hair
    {75420, 75420}, // Halloween hair
    {75620, 75620}, // Halloween hair
};
inline constexpr std::string_view EventFlags[] = {
    "easter_drop",
    "easter_magicegg_chance",
    "easter_rabbit",
    "easter_spawn_chance",
    "halloween_drop",
    "halloween_hair",
    "harvest_festival",
    "medal_part_drop",
    "mystery_box_drop",
    "mystery_box_logging",
    "mystery_box_prob",
    "mystery_box_vnum",
    "new_xmas_event",
    "olympia_costume_2",
    "ramadan_drop",
    "ramadan_reward",
    "valentine_drop",
    "xmas_boom",
    "xmas_firework",
    "xmas_santa",
    "xmas_snow",
    "xmas_sock",
    "xmas_song",
    "xmas_tree",
};
inline constexpr std::string_view Quests[] = {
    "arena_manager",
    "assassin_shop_box",
    "christmas_costume_shop_box",
    "christmas_santa",
    "christmas_tree",
    "dragon_soul",
    "dragon_soul_daily_gift",
    "dragon_soul_daily_gift_mgr",
    "dragon_soul_refine",
    "dragon_soul_shop",
    "event_easter_2012",
    "event_easter_2013",
    "event_halloween_hair",
    "event_mystery_box",
    "event_ramadan",
    "guild_war_bet",
    "guild_war_join",
    "guild_war_observer",
    "harvest_festival",
    "knut_shop_box",
    "mystery_key",
    "new_christmas_2012",
    "new_christmas_2012_gift_box",
    "new_christmas_2012_nog",
    "new_christmas_2012_sock",
    "new_christmas_gift_box",
    "new_easter_gift_box",
    "new_easter_gift_box_gf",
    "new_valentine_day_gift_box",
    "notify_test_server",
    "olympic_event_box",
    "ride_halloween",
    "ride_mystery_boxes",
    "ride_ramadan",
    "ride_xmas",
    "test_att_resist",
    "upgrade_mount",
};
inline bool ItemVnum(uint32_t vnum) {
    for (const auto& range : Items)
        if (vnum >= range.first && vnum <= range.last) return true;
    return false;
}
inline bool EventFlag(std::string_view name) {
    for (const auto candidate : EventFlags) if (name == candidate) return true;
    return false;
}
inline bool QuestName(std::string_view name) {
    for (const auto candidate : Quests) if (name == candidate) return true;
    return false;
}
} // namespace RetiredContent
