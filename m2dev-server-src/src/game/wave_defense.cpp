#include "stdafx.h"
#ifdef ENABLE_WAVE_DEFENSE
#include <cmath>
#include <string>
#include "wave_defense.h"
#include "char.h"
#include "char_manager.h"
#include "config.h"
#include "desc.h"
#include "dungeon.h"
#include "log.h"
#include "party.h"
#include "sectree_manager.h"
#include "utils.h"
#include "../common/length.h"
#include "../common/mailbox.h"

namespace
{
	EVENTINFO(wave_defense_tick_info)
	{
	};

	EVENTFUNC(wave_defense_tick)
	{
		return CWaveDefenseManager::instance().Tick() ? PASSES_PER_SEC(1) : 0;
	}

	uint32_t Now()
	{
		return static_cast<uint32_t>(get_global_time());
	}

	int DayIndex()
	{
		return static_cast<int>(get_global_time() / 86400);
	}

	// Calls f(ch) for every player on a (private) map.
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
}

CWaveDefenseManager::CWaveDefenseManager() : m_tick(nullptr)
{
}

CWaveDefenseManager::~CWaveDefenseManager()
{
	m_tick = nullptr;   // the event system is torn down with the core
}

void CWaveDefenseManager::Reply(LPCHARACTER ch, uint32_t sequence, uint8_t status)
{
	if (!ch || !ch->GetDesc())
		return;
	WaveDefense::State state{};
	state.sequence = sequence;
	state.status = status;
	ch->GetDesc()->Packet(&state, sizeof(state));
}

void CWaveDefenseManager::Request(LPCHARACTER ch, const WaveDefense::Request& request)
{
	if (!ch || !ch->IsPC() || !ch->GetDesc() || !WaveDefense::Valid(request))
		return;
	Reply(ch, request.sequence, Start(ch));
}

uint8_t CWaveDefenseManager::Start(LPCHARACTER ch)
{
	using namespace WaveDefense;
	if (ch->GetLevel() < MinLevel)
		return LowLevel;
	if (ch->GetDungeon() || ch->GetMapIndex() >= 10000 || ch->IsDead())
		return InDungeon;
	LPPARTY party = ch->GetParty();
	if (party && party->GetLeaderPID() != ch->GetPlayerID())
		return NotLeader;
	if (!SECTREE_MANAGER::instance().GetMap(ArenaMap))
		return NoArena;
	const uint32_t now = Now();
	auto cd = m_cooldown.find(ch->GetPlayerID());
	if (cd != m_cooldown.end() && now < cd->second)
		return Cooldown;

	LPDUNGEON dungeon = CDungeonManager::instance().Create(ArenaMap);
	if (!dungeon)
		return Failed;
	LPSECTREE_MAP map = SECTREE_MANAGER::instance().GetMap(dungeon->GetMapIndex());
	if (!map)
		return Failed;

	// Monster band and K25 scaling from the starter's party.
	int levelSum = ch->GetLevel(), members = 1;
	if (party)
	{
		levelSum = 0;
		members = 0;
		for (auto it = party->MemberBegin(); it != party->MemberEnd(); ++it)
			if (LPCHARACTER m = it->second.pCharacter)
			{
				levelSum += m->GetLevel();
				++members;
			}
		if (!members)
		{
			levelSum = ch->GetLevel();
			members = 1;
		}
	}
	const int average = levelSum / members;

	Run run;
	run.dungeonId = dungeon->GetId();
	run.mapIndex = dungeon->GetMapIndex();
	run.band = BandFor(average);
	run.sealX = map->m_setting.posSpawn.x + 600;
	run.sealY = map->m_setting.posSpawn.y;
	run.phase = Prepare;
	run.phaseEnds = now + PrepareSeconds;
#ifdef ENABLE_DUNGEON_FLOW
	dungeon->SetDifficulty(DifficultyFor(average));
#endif
	if (LPCHARACTER seal = CHARACTER_MANAGER::instance().SpawnMob(SealNpc, run.mapIndex, run.sealX, run.sealY, 0, true))
		seal->SetDungeon(dungeon);
	m_runs[run.dungeonId] = run;
	m_cooldown[ch->GetPlayerID()] = now + StartCooldownSec;

	if (party)
		dungeon->JoinParty(party);
	else
		dungeon->Join(ch);
	if (!m_tick)
		m_tick = event_create(wave_defense_tick, AllocEventInfo<wave_defense_tick_info>(), PASSES_PER_SEC(1));
	LogManager::instance().CharLog(ch, run.band, "WAVE_DEFENSE", "start");
	return Ok;
}

void CWaveDefenseManager::SpawnWave(Run& run)
{
	using namespace WaveDefense;
	LPDUNGEON dungeon = CDungeonManager::instance().Find(run.dungeonId);
	if (!dungeon)
		return;
	++run.wave;
	const Band& band = Bands[run.band];
	const int pawns = PawnsFor(run.wave);
	const int total = pawns + (BossWave(run.wave) ? 1 : 0);
	for (int i = 0; i < total; ++i)
	{
		const bool boss = i == pawns;
		const DWORD vnum = boss ? band.boss : band.pawns[(run.wave + i) % 6];
		const double angle = (2.0 * M_PI * i) / total + number(0, 30) * M_PI / 180.0;
		const int radius = boss ? 700 : number(900, 1400);
		const long x = run.sealX + static_cast<long>(std::cos(angle) * radius);
		const long y = run.sealY + static_cast<long>(std::sin(angle) * radius);
		LPCHARACTER mob = CHARACTER_MANAGER::instance().SpawnMob(vnum, run.mapIndex, x, y, 0, true);
		if (!mob)
			continue;
		mob->SetDungeon(dungeon);
		mob->SetAggressive();
		run.monsters.push_back(mob->GetVID());
	}
	run.phase = Wave;
	run.phaseEnds = Now() + (run.wave == MaxWave ? LastWaveSeconds : WaveSeconds);
	char notice[64];
	snprintf(notice, sizeof(notice), "Dalga %u/%u%s", run.wave, MaxWave, BossWave(run.wave) ? " - patron geliyor!" : "");
	dungeon->Notice(notice);
}

int CWaveDefenseManager::CountAlive(Run& run, int& nearCount)
{
	nearCount = 0;
	std::vector<DWORD> alive;
	alive.reserve(run.monsters.size());
	for (DWORD vid : run.monsters)
	{
		LPCHARACTER mob = CHARACTER_MANAGER::instance().Find(vid);
		if (!mob || mob->IsDead() || mob->GetMapIndex() != run.mapIndex)
			continue;
		alive.push_back(vid);
		if (DISTANCE_APPROX(mob->GetX() - run.sealX, mob->GetY() - run.sealY) <= WaveDefense::PressureRange)
			++nearCount;
	}
	run.monsters.swap(alive);
	return static_cast<int>(run.monsters.size());
}

void CWaveDefenseManager::Finish(Run& run, bool victory)
{
	using namespace WaveDefense;
	run.phase = victory ? Victory : Defeat;
	run.phaseEnds = Now() + EndSeconds;
	if (LPDUNGEON dungeon = CDungeonManager::instance().Find(run.dungeonId))
	{
		dungeon->Notice(victory ? "Mühür korundu! Bütün dalgalar temizlendi." : "Mühür düştü. Savunma sona erdi.");
		dungeon->KillAll();
	}
	if (run.paid)
		return;
	run.paid = true;
	const uint8_t cleared = run.cleared;
	const int64_t yang = RewardYang(cleared);
	const uint8_t dust = RewardDust(cleared);
	const int today = DayIndex();
	ForEachPlayer(run.mapIndex, [&](LPCHARACTER ch) {
		if (!yang && !dust)
			return;
		// One paid run per character per day; the flag is set before anything is given.
		if (ch->GetQuestFlag("wdef.day") == today)
		{
			ch->ChatPacket(CHAT_TYPE_INFO, "Kristal Savunmasi odulunu bugun zaten aldin.");
			return;
		}
		ch->SetQuestFlag("wdef.day", today);
		const int64_t room = static_cast<int64_t>(GOLD_MAX) - ch->GetGold();
		const int64_t pay = yang < room ? yang : (room > 0 ? room : 0);
		if (pay > 0)
			ch->PointChange(POINT_GOLD, static_cast<int>(pay), true);
		if (dust)
		{
#ifdef ENABLE_MAILBOX
			ch->GiveItemOrMail(DustVnum, dust, Mailbox::System);
#else
			ch->AutoGiveItem(DustVnum, dust);
#endif
		}
		LogManager::instance().CharLog(ch, cleared, "WAVE_DEFENSE", victory ? "victory" : "defeat");
		ch->ChatPacket(CHAT_TYPE_INFO, "Kristal Savunmasi: %u dalga, %lld Yang ve %u Muhur Tozu.", cleared, static_cast<long long>(pay), dust);
	});
}

void CWaveDefenseManager::Broadcast(const Run& run, uint32_t sequence, uint8_t status)
{
	WaveDefense::State state{};
	state.sequence = sequence;
	state.status = status;
	state.phase = run.phase;
	state.wave = run.wave;
	state.seal = static_cast<uint16_t>(MINMAX(0, run.seal, WaveDefense::SealMax));
	state.alive = static_cast<uint16_t>(MIN(run.monsters.size(), static_cast<size_t>(65535)));
	const uint32_t now = Now();
	state.secondsLeft = static_cast<uint16_t>(run.phaseEnds > now ? MIN(run.phaseEnds - now, 65535u) : 0);
	ForEachPlayer(run.mapIndex, [&state](LPCHARACTER ch) {
		if (ch->GetDesc())
			ch->GetDesc()->Packet(&state, sizeof(state));
	});
}

bool CWaveDefenseManager::Tick()
{
	using namespace WaveDefense;
	const uint32_t now = Now();
	for (auto it = m_runs.begin(); it != m_runs.end();)
	{
		Run& run = it->second;
		LPDUNGEON dungeon = CDungeonManager::instance().Find(run.dungeonId);
		bool anyone = false;
		if (dungeon)
			ForEachPlayer(run.mapIndex, [&anyone](LPCHARACTER) { anyone = true; });
		const bool ended = run.phase == Victory || run.phase == Defeat;
		// Gone once the arena is destroyed, or empty after the opening countdown.
		if (!dungeon || (!anyone && (run.phase != Prepare || now >= run.phaseEnds)) || (ended && now >= run.phaseEnds + 30))
		{
			if (dungeon && ended)
				dungeon->ExitAll();
			it = m_runs.erase(it);
			continue;
		}

		int nearCount = 0;
		const int alive = CountAlive(run, nearCount);
		bool changed = false;
		switch (run.phase)
		{
			case Prepare:
			case Pause:
				if (now >= run.phaseEnds)
				{
					SpawnWave(run);
					changed = true;
				}
				break;
			case Wave:
				run.seal -= Drain(nearCount);
				if (run.seal <= 0)
				{
					run.seal = 0;
					Finish(run, false);
					changed = true;
				}
				else if (alive == 0)
				{
					run.cleared = run.wave;
					if (run.wave >= MaxWave)
						Finish(run, true);
					else
					{
						run.phase = Pause;
						run.phaseEnds = now + PauseSeconds;
					}
					changed = true;
				}
				else if (now >= run.phaseEnds)
				{
					if (run.wave >= MaxWave)
						Finish(run, false);      // the last wave must be cleared in time
					else
						SpawnWave(run);          // the next wave joins the ones still alive
					changed = true;
				}
				break;
			default:
				if (now >= run.phaseEnds && dungeon)
				{
					dungeon->ExitAll();
					run.phaseEnds = now + 1000;  // erased once the arena is empty or destroyed
				}
				break;
		}
		if (changed || now % 2 == 0)
			Broadcast(run);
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
