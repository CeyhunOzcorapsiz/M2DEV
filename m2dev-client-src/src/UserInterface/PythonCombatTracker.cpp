#include "StdAfx.h"
#include "PythonCombatTracker.h"
#include "PythonCharacterManager.h"
#include "InstanceBase.h"
#include <algorithm>

CPythonCombatTracker::CPythonCombatTracker()
{
	ResetSession();
}

void CPythonCombatTracker::ResetSession()
{
	ResetDPS();
	m_dwLastActionTimeMs = 0;
	m_hasAction = false;
	m_recentTakenHits.clear();
	m_deathRecap = {};
}

CPythonCombatTracker::~CPythonCombatTracker()
{
}

void CPythonCombatTracker::ResetDPS()
{
	m_paused = false;
	m_elapsedMs = 0;
	m_runningSinceMs = 0;
	m_dps.dwTotalDamage = 0;
	m_dps.dwTotalHits = 0;
	m_dps.dwCritHits = 0;
	m_dps.dwPierceHits = 0;
	m_dps.dwStartTimeMs = 0;
	m_dps.dwLastHitTimeMs = 0;
	m_dps.dwPeakDPS = 0;
	m_dps.bActive = false;
	m_recentDealtHits.clear();
}

void CPythonCombatTracker::SetDPSActive(bool bActive)
{
	const DWORD now = CTimer::Instance().GetCurrentMillisecond();
	if (m_dps.bActive && !bActive)
		m_elapsedMs += now - m_runningSinceMs;
	else if (!m_dps.bActive && bActive)
	{
		m_runningSinceMs = now;
		m_recentDealtHits.clear();
	}
	m_paused = !bActive;
	m_dps.bActive = bActive;
	if (bActive && m_dps.dwStartTimeMs == 0)
	{
		m_dps.dwStartTimeMs = CTimer::Instance().GetCurrentMillisecond();
	}
}

void CPythonCombatTracker::OnDealDamage(DWORD dwTargetVID, DWORD dwDamage, BYTE bFlag)
{
	if (dwDamage == 0)
		return;

	DWORD dwCurTime = CTimer::Instance().GetCurrentMillisecond();
	m_dwLastActionTimeMs = dwCurTime;
	m_hasAction = true;

	// Auto-activate DPS session on first hit if inactive
	if (m_paused)
		return;
	if (!m_dps.bActive)
	{
		SetDPSActive(true);
	}

	m_dps.dwTotalDamage += dwDamage;
	m_dps.dwTotalHits++;
	m_dps.dwLastHitTimeMs = dwCurTime;

	if (bFlag & CInstanceBase::DAMAGE_CRITICAL)
		m_dps.dwCritHits++;
	if (bFlag & CInstanceBase::DAMAGE_PENETRATE)
		m_dps.dwPierceHits++;

	m_recentDealtHits.push_back(std::make_pair(dwCurTime, dwDamage));

	// Purge hits older than 2000 ms for rolling window
	while (!m_recentDealtHits.empty() && dwCurTime - m_recentDealtHits.front().first > 2000)
	{
		m_recentDealtHits.pop_front();
	}

	// Calculate instantaneous rolling DPS
	uint64_t dwRecentSum = 0;
	for (const auto& hit : m_recentDealtHits)
	{
		dwRecentSum += hit.second;
	}
	uint64_t dwCurDPS = dwRecentSum / 2;
	if (dwCurDPS > m_dps.dwPeakDPS)
		m_dps.dwPeakDPS = dwCurDPS;
}

void CPythonCombatTracker::OnTakeDamage(DWORD dwAttackerVID, DWORD dwDamage, BYTE bFlag)
{
	if (dwDamage == 0)
		return;

	DWORD dwCurTime = CTimer::Instance().GetCurrentMillisecond();
	m_dwLastActionTimeMs = dwCurTime;
	m_hasAction = true;

	std::string strAttacker = "Bilinmeyen Dusman";
	if (dwAttackerVID > 0)
	{
		CInstanceBase* pkInst = CPythonCharacterManager::Instance().GetInstancePtr(dwAttackerVID);
		if (pkInst)
		{
			const char* szName = pkInst->GetNameString();
			if (szName && *szName)
				strAttacker = szName;
		}
	}

	TDamageHitLog hit;
	hit.strAttackerName = strAttacker;
	hit.dwDamage = dwDamage;
	hit.bFlag = bFlag;
	hit.dwTimeMs = dwCurTime;

	m_recentTakenHits.push_back(hit);
	if (m_recentTakenHits.size() > 10)
		m_recentTakenHits.pop_front();
}

void CPythonCombatTracker::OnMainCharacterDead()
{
	DWORD dwCurTime = CTimer::Instance().GetCurrentMillisecond();
	m_deathRecap.dwDeathTimeMs = dwCurTime;
	m_deathRecap.recentHits.clear();
	m_deathRecap.dwRecentTotalDamage = 0;

	if (!m_recentTakenHits.empty() && dwCurTime - m_recentTakenHits.back().dwTimeMs <= 5000)
	{
		const TDamageHitLog& fatalHit = m_recentTakenHits.back();
		m_deathRecap.strKillerName = fatalHit.strAttackerName;
		m_deathRecap.dwFatalDamage = fatalHit.dwDamage;
		m_deathRecap.bFatalFlag = fatalHit.bFlag;

		// Calculate total damage taken in last 5000 ms and copy history (newest first)
		for (auto it = m_recentTakenHits.rbegin(); it != m_recentTakenHits.rend(); ++it)
		{
			if (dwCurTime - it->dwTimeMs <= 5000)
			{
				m_deathRecap.dwRecentTotalDamage += it->dwDamage;
			}
			if (dwCurTime - it->dwTimeMs <= 5000 && m_deathRecap.recentHits.size() < 8)
				m_deathRecap.recentHits.push_back(*it);
		}
	}
	else
	{
		m_deathRecap.strKillerName = "Bilinmeyen Dusman";
		m_deathRecap.dwFatalDamage = 0;
		m_deathRecap.bFatalFlag = 0;
	}
	// Keep the recap for the dialog, but do not reuse this life's hits on respawn.
	m_recentTakenHits.clear();
}

TDPSStats CPythonCombatTracker::GetDPSStats() const
{
	return m_dps;
}

uint64_t CPythonCombatTracker::GetCurrentDPS() const
{
	if (!m_dps.bActive || m_recentDealtHits.empty())
		return 0;

	DWORD dwCurTime = CTimer::Instance().GetCurrentMillisecond();
	uint64_t dwRecentSum = 0;
	for (const auto& hit : m_recentDealtHits)
	{
		if (dwCurTime - hit.first <= 2000)
			dwRecentSum += hit.second;
	}
	return dwRecentSum / 2;
}

DWORD CPythonCombatTracker::GetCombatTimeMs() const
{
	DWORD dwCurTime = CTimer::Instance().GetCurrentMillisecond();
	return m_elapsedMs + (m_dps.bActive ? dwCurTime - m_runningSinceMs : 0);
}

float CPythonCombatTracker::GetSecondsSinceLastAction() const
{
	if (!m_hasAction)
		return 999.0f;

	DWORD dwCurTime = CTimer::Instance().GetCurrentMillisecond();
	return float(dwCurTime - m_dwLastActionTimeMs) / 1000.0f;
}
