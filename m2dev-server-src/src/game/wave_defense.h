#pragma once
#ifdef ENABLE_WAVE_DEFENSE
#include <unordered_map>
#include <vector>
#include "../common/wave_defense.h"

// C3 Kristal Savunması runs, one per private arena (dungeon). Everything is decided here.
class CWaveDefenseManager : public singleton<CWaveDefenseManager>
{
public:
	CWaveDefenseManager();
	~CWaveDefenseManager();

	void Request(LPCHARACTER ch, const WaveDefense::Request& request);
	bool Tick();                        // once per second while any run exists

private:
	struct Run
	{
		DWORD dungeonId = 0;
		long mapIndex = 0;
		long sealX = 0, sealY = 0;
		uint8_t band = 0, wave = 0, cleared = 0;
		uint8_t phase = WaveDefense::Prepare;
		int seal = WaveDefense::SealMax;
		uint32_t phaseEnds = 0;
		bool paid = false;
		std::vector<DWORD> monsters;     // VIDs of the wave monsters
	};

	uint8_t Start(LPCHARACTER ch);
	void SpawnWave(Run& run);
	int CountAlive(Run& run, int& nearCount);
	void Finish(Run& run, bool victory);
	void Broadcast(const Run& run, uint32_t sequence = 0, uint8_t status = WaveDefense::Ok);
	void Reply(LPCHARACTER ch, uint32_t sequence, uint8_t status);

	std::unordered_map<DWORD, Run> m_runs;     // by dungeon id
	std::unordered_map<DWORD, uint32_t> m_cooldown;   // pid -> earliest next start
	LPEVENT m_tick;
};
#endif
