#pragma once

#ifdef ENABLE_BATTLE_PASS

#include <vector>
#include <string>
#include "char.h"
#include "singleton.h"

// D5.3 Sezon Yolculuğu: one free reward track per season, read from share/conf/season_pass.txt.
// Progress lives in the character's quest flags (bp.*) and is cleared when a new season id
// starts; daily and weekly missions restart with the server-local day and week. There is no
// premium track: nothing in it can be bought.
enum EBattlePassMissionType
{
	BP_MISSION_MONSTER = 1,
	BP_MISSION_STONE = 2,
	BP_MISSION_BOSS = 3,
	BP_MISSION_DUNGEON = 4,
	BP_MISSION_SWITCH = 5,
	BP_MISSION_REFINE = 6,
	BP_MISSION_BIOLOGIST = 7,
	BP_MISSION_MAX,
};

enum EBattlePassPeriod
{
	BP_PERIOD_SEASON = 0,
	BP_PERIOD_DAILY = 1,
	BP_PERIOD_WEEKLY = 2,
};

struct TBattlePassMission
{
	BYTE bId;
	BYTE bType;
	BYTE bPeriod;
	std::string strName;            // spaces are sent as '_' and restored by the client
	DWORD dwTargetCount;
	DWORD dwExpReward;
};

struct TBattlePassTier
{
	BYTE bTier;
	DWORD dwReqExp;
	DWORD dwFreeItemVnum;
	WORD wFreeItemCount;
};

class CBattlePassManager : public singleton<CBattlePassManager>
{
public:
	CBattlePassManager();
	virtual ~CBattlePassManager();

	void Initialize();
	bool Load(const char* path, std::string& error);
	const TBattlePassMission* GetMission(BYTE bId) const;
	const TBattlePassTier* GetTier(BYTE bTier) const;
	BYTE GetMaxTier() const { return (BYTE)m_vecTiers.size(); }
	const std::vector<TBattlePassMission>& GetMissions() const { return m_vecMissions; }
	const std::vector<TBattlePassTier>& GetTiers() const { return m_vecTiers; }
	bool IsSeasonActive() const;

	void TriggerProgress(LPCHARACTER ch, BYTE bType, DWORD dwAmount = 1);

	void SendBattlePassInfo(LPCHARACTER ch);
	void ClaimReward(LPCHARACTER ch, BYTE bTier, bool bIsPremium);
	void ClaimAllRewards(LPCHARACTER ch);
	void ActivatePremium(LPCHARACTER ch);

	// Pure period rules, shared with the tests.
	static int DayIndex(time_t localSeconds) { return static_cast<int>(localSeconds / 86400); }
	static int WeekIndex(time_t localSeconds) { return static_cast<int>((localSeconds / 86400 + 3) / 7); }  // weeks start on Monday

private:
	void EnsureSeason(LPCHARACTER ch);
	int PeriodStamp(BYTE period) const;
	int MissionProgress(LPCHARACTER ch, const TBattlePassMission& m);
	bool DeliverTier(LPCHARACTER ch, const TBattlePassTier& tier);

	std::vector<TBattlePassMission> m_vecMissions;
	std::vector<TBattlePassTier> m_vecTiers;
	int m_seasonId;
	time_t m_seasonStart;
	time_t m_seasonEnd;
	std::string m_seasonNameTr;
};

#endif
