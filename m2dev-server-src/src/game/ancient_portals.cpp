#include "stdafx.h"
#ifdef ENABLE_ANCIENT_PORTALS
#include <cmath>
#include <ctime>
#include <string>
#include "ancient_portals.h"
#include "char.h"
#include "char_manager.h"
#include "config.h"
#include "desc.h"
#include "dungeon.h"
#include "log.h"
#include "party.h"
#include "sectree_manager.h"
#include "utils.h"
#include "../common/dungeon_flow.h"
#include "../common/length.h"
#include "../common/mailbox.h"

namespace
{
	EVENTINFO(ancient_portal_tick_info)
	{
	};

	EVENTFUNC(ancient_portal_tick)
	{
		return CAncientPortalManager::instance().Tick() ? PASSES_PER_SEC(1) : 0;
	}

	uint32_t Now()
	{
		return static_cast<uint32_t>(get_global_time());
	}

	std::string ProgressFlag(uint8_t region)
	{
		return "portal.r" + std::to_string(region);
	}

	template <class F> void ForEachPlayer(long mapIndex, F f)
	{
		LPSECTREE_MAP map = SECTREE_MANAGER::instance().GetMap(mapIndex);
		if (!map)
			return;
		struct Visit
		{
			F& f;
			void operator()(LPENTITY entity)
			{
				if (entity->IsType(ENTITY_CHARACTER) && static_cast<LPCHARACTER>(entity)->IsPC())
					f(static_cast<LPCHARACTER>(entity));
			}
		} visit{f};
		map->for_each(visit);
	}

	void GiveDust(LPCHARACTER ch, uint16_t amount)
	{
		while (amount > 0)
		{
			const BYTE part = static_cast<BYTE>(MIN(amount, static_cast<uint16_t>(200)));
#ifdef ENABLE_MAILBOX
			ch->GiveItemOrMail(AncientPortals::DustVnum, part, Mailbox::System);
#else
			ch->AutoGiveItem(AncientPortals::DustVnum, part);
#endif
			amount -= part;
		}
	}
}

CAncientPortalManager::CAncientPortalManager() : m_tick(nullptr)
{
}

CAncientPortalManager::~CAncientPortalManager()
{
	m_tick = nullptr;   // the event system is torn down with the core
}

int CAncientPortalManager::WeekIndex()
{
	const time_t now = get_global_time();
	struct tm local{}, utc{};
#ifdef _WIN32
	localtime_s(&local, &now);
	gmtime_s(&utc, &now);
#else
	localtime_r(&now, &local);
	gmtime_r(&now, &utc);
#endif
	utc.tm_isdst = local.tm_isdst;
	const time_t localSeconds = now + static_cast<time_t>(difftime(mktime(&local), mktime(&utc)));
	return static_cast<int>((localSeconds / 86400 + 3) / 7);   // weeks start on Monday
}

void CAncientPortalManager::Send(LPCHARACTER ch, uint32_t sequence, uint8_t action, uint8_t status)
{
	if (!ch || !ch->GetDesc())
		return;
	AncientPortals::Info info{};
	info.sequence = sequence;
	info.action = action;
	info.status = status;
	const int week = WeekIndex();
	info.mutators[0] = AncientPortals::WeeklyMutator(week, 0);
	info.mutators[1] = AncientPortals::WeeklyMutator(week, 1);
	for (uint8_t r = 0; r < AncientPortals::RegionCount; ++r)
		info.cleared[r] = static_cast<uint8_t>(MINMAX(0, ch->GetQuestFlag(ProgressFlag(r)), AncientPortals::MaxTier));
	ch->GetDesc()->Packet(&info, sizeof(info));
}

void CAncientPortalManager::Request(LPCHARACTER ch, const AncientPortals::Request& request)
{
	if (!ch || !ch->IsPC() || !ch->GetDesc() || !AncientPortals::Valid(request))
		return;
	const uint8_t status = request.action == AncientPortals::Start ? Start(ch, request.region, request.tier) : AncientPortals::Ok;
	Send(ch, request.sequence, request.action, status);
}

uint8_t CAncientPortalManager::Start(LPCHARACTER ch, uint8_t regionIndex, uint8_t tier)
{
	using namespace AncientPortals;
	const Region& region = Regions[regionIndex];
	if (ch->GetLevel() < region.minLevel)
		return LowLevel;
	if (ch->GetDungeon() || ch->GetMapIndex() >= 10000 || ch->IsDead())
		return InDungeon;
	LPPARTY party = ch->GetParty();
	if (party && party->GetLeaderPID() != ch->GetPlayerID())
		return NotLeader;
	if (tier > ch->GetQuestFlag(ProgressFlag(regionIndex)) + 1)
		return Locked;
	if (!SECTREE_MANAGER::instance().GetMap(region.map))
		return NoMap;
	const uint32_t now = Now();
	auto cd = m_cooldown.find(ch->GetPlayerID());
	if (cd != m_cooldown.end() && now < cd->second)
		return Cooldown;
	if (ch->CountSpecifyItem(DustVnum) < CostDust(tier))
		return NoDust;
	if (ch->GetGold() < CostYang(tier))
		return NoYang;

	// Pay first; a failed instance gives everything back.
	ch->RemoveSpecifyItem(DustVnum, CostDust(tier));
	ch->PointChange(POINT_GOLD, -static_cast<int>(CostYang(tier)), true);
	LPDUNGEON dungeon = CDungeonManager::instance().Create(region.map);
	if (!dungeon || !SECTREE_MANAGER::instance().GetMap(dungeon->GetMapIndex()))
	{
		ch->PointChange(POINT_GOLD, static_cast<int>(CostYang(tier)), true);
		GiveDust(ch, CostDust(tier));
		return Failed;
	}

	const int week = WeekIndex();
	Run run;
	run.dungeonId = dungeon->GetId();
	run.mapIndex = dungeon->GetMapIndex();
	run.payer = ch->GetPlayerID();
	run.region = regionIndex;
	run.tier = tier;
	run.week = week;
	run.total = MonstersFor(tier, week);
	run.startedAt = now;
	run.endsAt = now + static_cast<uint32_t>(LimitFor(week));
#ifdef ENABLE_DUNGEON_FLOW
	dungeon->SetDifficulty(DifficultyFor(tier, week));
	dungeon->SetGoal(1, DungeonFlow::Monsters, run.total, "", LimitFor(week));
#endif
	m_runs[run.dungeonId] = run;
	m_cooldown[ch->GetPlayerID()] = now + StartCooldownSec;
	if (party)
		dungeon->JoinParty(party);
	else
		dungeon->Join(ch);
	if (!m_tick)
		m_tick = event_create(ancient_portal_tick, AllocEventInfo<ancient_portal_tick_info>(), PASSES_PER_SEC(1));
	LogManager::instance().CharLog(ch, tier, "ANCIENT_PORTAL", ProgressFlag(regionIndex).c_str());   // ASCII: the log table is latin1
	return Ok;
}

void CAncientPortalManager::SpawnPack(Run& run, LPDUNGEON dungeon, int count)
{
	// Packs appear around a player still in the instance, so the run follows the party.
	LPCHARACTER anchor = nullptr;
	ForEachPlayer(run.mapIndex, [&anchor](LPCHARACTER ch) { if (!anchor && !ch->IsDead()) anchor = ch; });
	if (!anchor)
		return;
	const AncientPortals::Region& region = AncientPortals::Regions[run.region];
	const double base = number(0, 359) * M_PI / 180.0;
	for (int i = 0; i < count && run.spawned < run.total; ++i)
	{
		const double angle = base + number(-25, 25) * M_PI / 180.0;
		const int radius = number(900, 1500);
		const long x = anchor->GetX() + static_cast<long>(std::cos(angle) * radius) + number(-150, 150);
		const long y = anchor->GetY() + static_cast<long>(std::sin(angle) * radius) + number(-150, 150);
		LPCHARACTER mob = CHARACTER_MANAGER::instance().SpawnMob(region.pawns[number(0, 5)], run.mapIndex, x, y, 0, true);
		if (!mob)
			continue;
		mob->SetDungeon(dungeon);
		mob->SetAggressive();
		run.monsters.push_back(mob->GetVID());
		++run.spawned;
	}
}

void CAncientPortalManager::Finish(Run& run, bool success)
{
	using namespace AncientPortals;
	run.stage = success ? 3 : 4;
	run.finishedAt = Now();
	LPDUNGEON dungeon = CDungeonManager::instance().Find(run.dungeonId);
	if (dungeon)
	{
		dungeon->Notice(success ? "Geçit temizlendi!" : "Süre doldu, geçit kapanıyor.");
		if (!success)
			dungeon->KillAll();
	}
	if (!success)
		return;
	const Region& region = Regions[run.region];
	ForEachPlayer(run.mapIndex, [&](LPCHARACTER ch) {
		const std::string flag = ProgressFlag(run.region);
		const bool firstClear = ch->GetQuestFlag(flag) < run.tier;
		if (firstClear)
			ch->SetQuestFlag(flag, run.tier);      // progress before any reward
		uint16_t dust = 0;
		int64_t yang = 0;
		if (ch->GetPlayerID() == run.payer)
		{
			dust = RewardDust(run.tier, run.week, firstClear);
			yang = RewardYang(run.tier, run.week);
		}
		else if (firstClear)
			dust = static_cast<uint16_t>(10 * run.tier);   // one-time first-clear share for the party
		const int64_t room = static_cast<int64_t>(GOLD_MAX) - ch->GetGold();
		const int64_t pay = yang < room ? yang : (room > 0 ? room : 0);
		if (pay > 0)
			ch->PointChange(POINT_GOLD, static_cast<int>(pay), true);
		if (dust)
			GiveDust(ch, dust);
		LogManager::instance().CharLog(ch, run.tier, "ANCIENT_PORTAL_CLEAR", ProgressFlag(run.region).c_str());
		ch->ChatPacket(CHAT_TYPE_INFO, "%s %u. kademe temizlendi: %lld Yang, %u Muhur Tozu.", region.nameTr, run.tier, static_cast<long long>(pay), dust);
	});
}

bool CAncientPortalManager::Tick()
{
	const uint32_t now = Now();
	for (auto it = m_runs.begin(); it != m_runs.end();)
	{
		Run& run = it->second;
		LPDUNGEON dungeon = CDungeonManager::instance().Find(run.dungeonId);
		bool anyone = false;
		if (dungeon)
			ForEachPlayer(run.mapIndex, [&anyone](LPCHARACTER) { anyone = true; });
		const bool ended = run.stage >= 3;
		if (!dungeon || (!anyone && now >= run.startedAt + 30) || (run.exited && now >= run.finishedAt + AncientPortals::EndSeconds + 60))
		{
			it = m_runs.erase(it);
			continue;
		}
		if (ended)
		{
			if (!run.exited && now >= run.finishedAt + AncientPortals::EndSeconds)
			{
				dungeon->ExitAll();
				run.exited = true;
			}
			++it;
			continue;
		}
		if (now >= run.endsAt)
		{
			Finish(run, false);
			++it;
			continue;
		}
		// Forget dead or vanished monsters; keep 12-18 alive while the stage needs more.
		std::vector<DWORD> alive;
		for (DWORD vid : run.monsters)
			if (LPCHARACTER mob = CHARACTER_MANAGER::instance().Find(vid))
				if (!mob->IsDead() && mob->GetMapIndex() == run.mapIndex)
					alive.push_back(vid);
		run.monsters.swap(alive);
#ifdef ENABLE_DUNGEON_FLOW
		if (run.stage == 1)
		{
			if (dungeon->IsGoalCleared())
			{
				run.stage = 2;
				const AncientPortals::Region& region = AncientPortals::Regions[run.region];
				LPCHARACTER anchor = nullptr;
				ForEachPlayer(run.mapIndex, [&anchor](LPCHARACTER ch) { if (!anchor && !ch->IsDead()) anchor = ch; });
				if (anchor)
					if (LPCHARACTER boss = CHARACTER_MANAGER::instance().SpawnMob(region.boss, run.mapIndex, anchor->GetX() + 700, anchor->GetY(), 0, true))
					{
						boss->SetDungeon(dungeon);
						boss->SetAggressive();
					}
				dungeon->SetGoal(2, DungeonFlow::Bosses, 1, "", static_cast<int>(run.endsAt - now));
				dungeon->Notice("Geçidin bekçisi geldi!");
			}
			else if (run.monsters.size() < 12 && run.spawned < run.total)
				SpawnPack(run, dungeon, 6);
		}
		else if (run.stage == 2 && dungeon->IsGoalCleared())
			Finish(run, true);
#else
		Finish(run, false);
#endif
		++it;
	}
	if (m_runs.empty())
	{
		m_tick = nullptr;
		return false;
	}
	return true;
}
#endif
