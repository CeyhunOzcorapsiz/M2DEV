#pragma once

#include "../EterBase/Singleton.h"
#include "../EterBase/Timer.h"
#include <string>
#include <vector>
#include <deque>
#include <cstdint>

struct TDamageHitLog
{
	std::string strAttackerName;
	DWORD dwDamage;
	BYTE bFlag;
	DWORD dwTimeMs;
};

struct TDPSStats
{
	uint64_t dwTotalDamage;
	DWORD dwTotalHits;
	DWORD dwCritHits;
	DWORD dwPierceHits;
	DWORD dwStartTimeMs;
	DWORD dwLastHitTimeMs;
	uint64_t dwPeakDPS;
	bool bActive;
};

struct TDeathRecap
{
	std::string strKillerName;
	DWORD dwFatalDamage;
	BYTE bFatalFlag;
	DWORD dwDeathTimeMs;
	uint64_t dwRecentTotalDamage;
	std::vector<TDamageHitLog> recentHits;
};

class CPythonCombatTracker : public CSingleton<CPythonCombatTracker>
{
public:
	CPythonCombatTracker();
	virtual ~CPythonCombatTracker();

	void OnDealDamage(DWORD dwTargetVID, DWORD dwDamage, BYTE bFlag);
	void OnTakeDamage(DWORD dwAttackerVID, DWORD dwDamage, BYTE bFlag);
	void OnMainCharacterDead();

	void ResetDPS();
	void ResetSession();
	void SetDPSActive(bool bActive);
	bool IsDPSActive() const { return m_dps.bActive; }

	TDPSStats GetDPSStats() const;
	uint64_t GetCurrentDPS() const;
	DWORD GetCombatTimeMs() const;

	TDeathRecap GetDeathRecap() const { return m_deathRecap; }
	float GetSecondsSinceLastAction() const;

private:
	TDPSStats m_dps;
	std::deque<std::pair<DWORD, DWORD>> m_recentDealtHits; // timeMs, damage

	std::deque<TDamageHitLog> m_recentTakenHits;
	TDeathRecap m_deathRecap;

	DWORD m_dwLastActionTimeMs;
	bool m_hasAction = false;
	bool m_paused = false;
	DWORD m_elapsedMs = 0;
	DWORD m_runningSinceMs = 0;
};
