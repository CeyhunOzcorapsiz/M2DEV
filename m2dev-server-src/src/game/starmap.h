#ifndef __INC_STARMAP_H__
#define __INC_STARMAP_H__

#include <cstdint>
#include <string>
#include <unordered_map>
#include <vector>
#include "common/tables.h"
#include "packet_structs.h"

#ifdef ENABLE_STARMAP_SYSTEM

constexpr uint16_t STARMAP_MAX_NODES = 160;
constexpr uint16_t STARMAP_MAX_MASTERY_LEVEL = 150;
constexpr uint8_t  STARMAP_CONSTELLATION_COUNT = 4;
constexpr uint8_t  STARMAP_BUILD_SLOTS = 3;

struct TStarMapNode
{
	uint16_t id;
	uint8_t  constellation;
	uint8_t  tier;
	uint8_t  cost;
	uint16_t parent_id;
	uint8_t  apply_type1;
	int32_t  apply_value1;
	uint8_t  apply_type2;
	int32_t  apply_value2;
	int16_t  pos_x;
	int16_t  pos_y;
	std::string name;
	std::string desc;
};

class CHARACTER;

class CStarMapManager : public singleton<CStarMapManager>
{
public:
	CStarMapManager();
	virtual ~CStarMapManager();

	bool LoadConfig(const char* c_pszFileName);

	const TStarMapNode* GetNode(uint16_t id) const;
	uint16_t GetTotalPointsEarned(uint16_t mastery_level) const;
	uint16_t CalculateSpentPoints(const uint8_t* active_nodes) const;
	uint16_t GetAvailablePoints(LPCHARACTER ch) const;
	uint32_t GetMasteryNextExp(uint16_t mastery_level) const;

	bool IsNodeUnlocked(const uint8_t* active_nodes, uint16_t node_id) const;
	void SetNodeUnlocked(uint8_t* active_nodes, uint16_t node_id, bool unlocked) const;
	bool CanUnlockNode(LPCHARACTER ch, uint16_t node_id) const;

	// Drops unknown nodes and resets the active tree if it breaks the point, parent or keystone rules.
	bool Sanitize(TStarMapData& data, uint16_t mastery_level) const;

	void ProcessPacket(LPCHARACTER ch, const char* c_pData);
	bool UnlockNode(LPCHARACTER ch, uint16_t node_id);
	bool Respec(LPCHARACTER ch);
	bool SaveBuild(LPCHARACTER ch, uint8_t slot);
	bool LoadBuild(LPCHARACTER ch, uint8_t slot);

	void SendStarMapInfo(LPCHARACTER ch);
	void ApplyBonuses(LPCHARACTER ch);

private:
	std::unordered_map<uint16_t, TStarMapNode> m_nodes;
	uint8_t ParseApplyType(const std::string& str) const;
	uint16_t GetExclusiveKeystone(uint16_t node_id) const;
};

#endif // ENABLE_STARMAP_SYSTEM
#endif // __INC_STARMAP_H__
