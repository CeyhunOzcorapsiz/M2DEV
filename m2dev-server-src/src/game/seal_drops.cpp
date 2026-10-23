#include "stdafx.h"
#ifdef ENABLE_SEAL_DROPS
#include "char.h"
#include "item.h"
#include "item_manager.h"
#include "utils.h"
#ifdef ENABLE_DUNGEON_FLOW
#include "dungeon.h"
#endif
#include "common/seal_drops.h"
#ifdef ENABLE_RUNE_CIRCLE
#include "common/rune_rules.h"
#endif
#include <vector>
static_assert(MOB_RANK_BOSS == 4 && MOB_RANK_KING == 5, "SealDrops::Classify assumes these ranks");
// K27: overhaul goods drop through the normal drop list, so ownership, party rules and the K18
// base looting all apply unchanged.
void AppendSealDrops(LPCHARACTER victim, LPCHARACTER killer, std::vector<LPITEM>& out)
{
	using namespace SealDrops;
	if (!victim || !killer || !killer->IsPC() || victim->IsPC())
		return;
	const Source source = Classify(victim->IsStone(), victim->GetMobRank(), int(victim->GetLevel()) - int(killer->GetLevel()));
	if (source == Ignore)
		return;
	const Rates& r = Table[source];
	auto roll = [](uint16_t chance) { return chance && number(1, 10000) <= chance; };
	auto add = [&out](uint32_t vnum, uint32_t count) {
		if (LPITEM item = ITEM_MANAGER::instance().CreateItem(vnum, count))
			out.push_back(item);
	};
	if (roll(r.dust))
		add(Dust, uint32_t(number(r.dustMin, r.dustMax)));
	if (roll(r.draft))
		add(DraftBase + uint32_t(number(0, 3)), 1);
	if (roll(r.seal) && CanRollSeal(killer->GetJob(), killer->GetSkillGroup()))
		add(SealFor(killer->GetJob(), killer->GetSkillGroup(), uint32_t(number(0, 1)), uint32_t(number(0, 29))), 1);
	if (roll(r.oath))
		add(OathBase + uint32_t(number(0, NormalOaths - 1)), 1);
	if (roll(r.heavyOath))
		add(OathBase + NormalOaths + uint32_t(number(0, HeavyOaths - 1)), 1);
	if (roll(r.ink))
		add(Ink, 1);
	if (roll(r.companion))
		add(CompanionBase + uint32_t(number(0, CompanionRoles - 1)), 1);
#ifdef ENABLE_DUNGEON_FLOW
	// K6/K23: the inscription comes only from king bosses of Usta/Efsane dungeons.
	if (source == King && victim->GetDungeon() && victim->GetDungeon()->GetDifficulty() >= DungeonFlow::Master && roll(r.inscription))
		add(Inscription, 1);
#endif
#ifdef ENABLE_RUNE_CIRCLE
	// K29: runes come from dungeons and bosses (Rune::Drops publishes the chances).
	uint8_t difficulty = 0;
#ifdef ENABLE_DUNGEON_FLOW
	if (victim->GetDungeon())
		difficulty = DungeonFlow::ClampDifficulty(victim->GetDungeon()->GetDifficulty());
#endif
	const Rune::DropChance runes = Rune::Drops(difficulty, uint8_t(victim->GetMobRank()), victim->IsStone());
	// A rune the killer already owns drops as Rün Tozu (the only source of dust).
	auto addRune = [&](bool skill) {
		const uint32_t vnum = Rune::VnumOf(Rune::PickRune(skill, uint32_t(number(0, 9999))));
		if (killer->OwnsRune(vnum))
			add(Rune::DustVnum, Rune::DustPerDuplicate[skill ? 1 : 0]);
		else
			add(vnum, 1);
	};
	if (roll(runes.circle))
		addRune(false);
	if (roll(runes.skill))
		addRune(true);
#endif
}
#endif
