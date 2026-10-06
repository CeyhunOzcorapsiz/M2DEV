#pragma once

#ifdef ENABLE_BATTLE_PASS

#include <vector>
#include <string>
#include "char.h"
#include "singleton.h"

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

struct TBattlePassMission
{
	BYTE bId;
	BYTE bType;
	std::string strName;
	DWORD dwTargetCount;
	DWORD dwExpReward;
};

struct TBattlePassTier
{
	BYTE bTier;
	DWORD dwReqExp;
	DWORD dwFreeItemVnum;
	WORD wFreeItemCount;
	DWORD dwPremItemVnum;
	WORD wPremItemCount;
};

class CBattlePassManager : public singleton<CBattlePassManager>
{
public:
	CBattlePassManager();
	virtual ~CBattlePassManager();

	void Initialize();
	const TBattlePassMission* GetMission(BYTE bId) const;
	const TBattlePassTier* GetTier(BYTE bTier) const;
	BYTE GetMaxTier() const { return (BYTE)m_vecTiers.size(); }
	const std::vector<TBattlePassMission>& GetMissions() const { return m_vecMissions; }
	const std::vector<TBattlePassTier>& GetTiers() const { return m_vecTiers; }

	void TriggerProgress(LPCHARACTER ch, BYTE bType, DWORD dwAmount = 1);

	void SendBattlePassInfo(LPCHARACTER ch);
	void ClaimReward(LPCHARACTER ch, BYTE bTier, bool bIsPremium);
	void ClaimAllRewards(LPCHARACTER ch);
	void ActivatePremium(LPCHARACTER ch);

private:
	std::vector<TBattlePassMission> m_vecMissions;
	std::vector<TBattlePassTier> m_vecTiers;
};

#endif
