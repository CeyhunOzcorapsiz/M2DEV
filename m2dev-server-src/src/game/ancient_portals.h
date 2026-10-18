#pragma once
#ifdef ENABLE_ANCIENT_PORTALS
#include <unordered_map>
#include <vector>
#include "../common/ancient_portals.h"

// C2 Kadim Geçitler runs, one per private copy of a region map. Everything is decided here.
class CAncientPortalManager : public singleton<CAncientPortalManager>
{
public:
	CAncientPortalManager();
	~CAncientPortalManager();

	void Request(LPCHARACTER ch, const AncientPortals::Request& request);
	bool Tick();
	static int WeekIndex();

private:
	struct Run
	{
		DWORD dungeonId = 0;
		long mapIndex = 0;
		DWORD payer = 0;              // only the character who paid gets the Yang/Dust reward
		uint8_t region = 0, tier = 1;
		int week = 0;
		int stage = 1;                // 1 monsters, 2 boss, 3 cleared, 4 failed
		int total = 0, spawned = 0;
		uint32_t startedAt = 0, endsAt = 0, finishedAt = 0;
		bool exited = false;
		std::vector<DWORD> monsters;
	};

	uint8_t Start(LPCHARACTER ch, uint8_t region, uint8_t tier);
	void Send(LPCHARACTER ch, uint32_t sequence, uint8_t action, uint8_t status);
	void SpawnPack(Run& run, LPDUNGEON dungeon, int count);
	void Finish(Run& run, bool success);

	std::unordered_map<DWORD, Run> m_runs;
	std::unordered_map<DWORD, uint32_t> m_cooldown;
	LPEVENT m_tick;
};
#endif
