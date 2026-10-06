#pragma once

#ifdef ENABLE_BIOLOGIST_SYSTEM

#include <vector>
#include <string>
#include "char.h"
#include "singleton.h"

struct TBiologistReward
{
	BYTE bApplyType;
	long lValue;
};

struct TBiologistMission
{
	BYTE bMissionId;
	BYTE bRequiredLevel;
	DWORD dwItemVnum;
	WORD wRequiredCount;
	DWORD dwSoulStoneVnum;
	DWORD dwCooldownSec;
	BYTE bBaseChance;
	std::string strMissionName;
	std::vector<TBiologistReward> vecRewards;
	std::vector<TBiologistReward> vecChoice2;
	std::vector<TBiologistReward> vecChoice3;
};

class CBiologistManager : public singleton<CBiologistManager>
{
public:
	CBiologistManager();
	virtual ~CBiologistManager();

	void Initialize();
	const TBiologistMission* GetMission(BYTE bMissionId) const;
	BYTE GetMaxMission() const { return (BYTE)m_vecMissions.size(); }

	void SendBiologistInfo(LPCHARACTER ch);
	void DeliverItem(LPCHARACTER ch);
	void DeliverSoulStone(LPCHARACTER ch);
	void UseElixir(LPCHARACTER ch);
	void ResetCooldown(LPCHARACTER ch);
	void SelectReward(LPCHARACTER ch, BYTE bChoiceIndex);

	void ApplyReward(LPCHARACTER ch, const std::vector<TBiologistReward>& rewards);

private:
	std::vector<TBiologistMission> m_vecMissions;
};

#endif
