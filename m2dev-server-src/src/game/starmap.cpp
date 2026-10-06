#include "stdafx.h"
#include "starmap.h"
#include "char.h"
#include "desc.h"
#include "utils.h"
#include <fstream>
#include <sstream>
#include <algorithm>

#ifdef ENABLE_STARMAP_SYSTEM

CStarMapManager::CStarMapManager()
{
}

CStarMapManager::~CStarMapManager()
{
}

static std::string TrimString(const std::string& str)
{
	size_t first = str.find_first_not_of(" \t\r\n");
	if (first == std::string::npos)
		return "";
	size_t last = str.find_last_not_of(" \t\r\n");
	return str.substr(first, (last - first + 1));
}

static std::string Unquote(const std::string& str)
{
	std::string s = TrimString(str);
	if (s.size() >= 2 && s.front() == '"' && s.back() == '"')
		return s.substr(1, s.size() - 2);
	return s;
}

uint8_t CStarMapManager::ParseApplyType(const std::string& str) const
{
	std::string s = TrimString(str);
	if (s.empty() || s == "0" || s == "APPLY_NONE")
		return APPLY_NONE;

	if (s == "APPLY_ATT_GRADE_BONUS") return APPLY_ATT_GRADE_BONUS;
	if (s == "APPLY_MAGIC_ATT_GRADE") return APPLY_MAGIC_ATT_GRADE;
	if (s == "APPLY_CRITICAL_PCT") return APPLY_CRITICAL_PCT;
	if (s == "APPLY_PENETRATE_PCT") return APPLY_PENETRATE_PCT;
	if (s == "APPLY_ATT_SPEED") return APPLY_ATT_SPEED;
	if (s == "APPLY_MOV_SPEED") return APPLY_MOV_SPEED;
	if (s == "APPLY_MAX_HP_PCT") return APPLY_MAX_HP_PCT;
	if (s == "APPLY_MAX_HP") return APPLY_MAX_HP;
	if (s == "APPLY_DEF_GRADE_BONUS") return APPLY_DEF_GRADE_BONUS;
	if (s == "APPLY_MAGIC_DEF_GRADE") return APPLY_MAGIC_DEF_GRADE;
	if (s == "APPLY_BLOCK") return APPLY_BLOCK;
	if (s == "APPLY_REFLECT_MELEE") return APPLY_REFLECT_MELEE;
	if (s == "APPLY_NORMAL_HIT_DEFEND_BONUS") return APPLY_NORMAL_HIT_DEFEND_BONUS;
	if (s == "APPLY_ATTBONUS_MONSTER") return APPLY_ATTBONUS_MONSTER;
	if (s == "APPLY_ATTBONUS_METIN") return APPLY_ATTBONUS_METIN;
	if (s == "APPLY_ATTBONUS_BOSS") return APPLY_ATTBONUS_BOSS;
	if (s == "APPLY_NORMAL_HIT_DAMAGE_BONUS") return APPLY_NORMAL_HIT_DAMAGE_BONUS;
	if (s == "APPLY_SKILL_DAMAGE_BONUS") return APPLY_SKILL_DAMAGE_BONUS;
	if (s == "APPLY_GOLD_DOUBLE_BONUS") return APPLY_GOLD_DOUBLE_BONUS;
	if (s == "APPLY_ITEM_DROP_BONUS") return APPLY_ITEM_DROP_BONUS;
	if (s == "APPLY_EXP_DOUBLE_BONUS") return APPLY_EXP_DOUBLE_BONUS;
	if (s == "APPLY_POISON_REDUCE") return APPLY_POISON_REDUCE;
	if (s == "APPLY_HP_REGEN") return APPLY_HP_REGEN;

	// Fallback to numeric
	try
	{
		return static_cast<uint8_t>(std::stoi(s));
	}
	catch (...)
	{
		sys_err("CStarMapManager: Unknown apply type string: %s", s.c_str());
		return APPLY_NONE;
	}
}

bool CStarMapManager::LoadConfig(const char* c_pszFileName)
{
	std::ifstream file(c_pszFileName);
	if (!file.is_open())
	{
		sys_err("CStarMapManager: Failed to open %s", c_pszFileName);
		return false;
	}

	m_nodes.clear();

	std::string line;
	TStarMapNode currentNode;
	bool inNode = false;

	while (std::getline(file, line))
	{
		std::string trimmed = TrimString(line);
		if (trimmed.empty() || trimmed[0] == '#')
			continue;

		if (trimmed.rfind("Group Node_", 0) == 0)
		{
			inNode = true;
			memset(&currentNode, 0, sizeof(TStarMapNode));
			continue;
		}

		if (trimmed == "{")
			continue;

		if (trimmed == "}")
		{
			if (inNode && currentNode.id > 0)
			{
				m_nodes[currentNode.id] = currentNode;
			}
			inNode = false;
			continue;
		}

		if (inNode)
		{
			std::istringstream iss(trimmed);
			std::string key;
			iss >> key;
			std::string value;
			std::getline(iss, value);
			value = TrimString(value);

			if (key == "Id")
				currentNode.id = static_cast<uint16_t>(std::stoi(value));
			else if (key == "Constellation")
				currentNode.constellation = static_cast<uint8_t>(std::stoi(value));
			else if (key == "Tier")
				currentNode.tier = static_cast<uint8_t>(std::stoi(value));
			else if (key == "Cost")
				currentNode.cost = static_cast<uint8_t>(std::stoi(value));
			else if (key == "ParentNode")
				currentNode.parent_id = static_cast<uint16_t>(std::stoi(value));
			else if (key == "ApplyType1")
				currentNode.apply_type1 = ParseApplyType(value);
			else if (key == "ApplyValue1")
				currentNode.apply_value1 = std::stoi(value);
			else if (key == "ApplyType2")
				currentNode.apply_type2 = ParseApplyType(value);
			else if (key == "ApplyValue2")
				currentNode.apply_value2 = std::stoi(value);
			else if (key == "PosX")
				currentNode.pos_x = static_cast<int16_t>(std::stoi(value));
			else if (key == "PosY")
				currentNode.pos_y = static_cast<int16_t>(std::stoi(value));
			else if (key == "Name")
				currentNode.name = Unquote(value);
			else if (key == "Desc")
				currentNode.desc = Unquote(value);
		}
	}

	sys_log(0, "CStarMapManager: Loaded %u Star Map nodes successfully from %s", (uint32_t)m_nodes.size(), c_pszFileName);
	return true;
}

const TStarMapNode* CStarMapManager::GetNode(uint16_t id) const
{
	auto it = m_nodes.find(id);
	if (it != m_nodes.end())
		return &it->second;
	return nullptr;
}

uint16_t CStarMapManager::GetTotalPointsEarned(uint16_t mastery_level) const
{
	uint16_t total = 0;
	for (uint16_t lvl = 1; lvl <= mastery_level; ++lvl)
	{
		total += 1;
		if (lvl % 25 == 0)
			total += 2;
	}
	return total;
}

uint16_t CStarMapManager::CalculateSpentPoints(const uint8_t* active_nodes) const
{
	uint16_t spent = 0;
	for (const auto& pair : m_nodes)
	{
		if (IsNodeUnlocked(active_nodes, pair.first))
		{
			spent += pair.second.cost;
		}
	}
	return spent;
}

uint16_t CStarMapManager::GetAvailablePoints(LPCHARACTER ch) const
{
	if (!ch)
		return 0;

	uint16_t mastery_level = ch->GetPoint(POINT_MASTERY_LEVEL);
	uint16_t total = GetTotalPointsEarned(mastery_level);
	uint16_t spent = CalculateSpentPoints(ch->GetStarMapData().active_nodes);
	return (total > spent) ? (total - spent) : 0;
}

uint32_t CStarMapManager::GetMasteryNextExp(uint16_t mastery_level) const
{
	if (mastery_level >= STARMAP_MAX_MASTERY_LEVEL)
		return 0;

	// Character points are stored as 32-bit long, so the curve has to stay below INT_MAX (max ~1.94B at level 149).
	constexpr uint64_t MAX_MASTERY_EXP = 2000000000ULL;
	uint64_t base_exp = 50000000ULL;
	uint64_t step_exp = 12500000ULL * (mastery_level + 1);
	uint64_t total_exp = std::min(base_exp + step_exp, MAX_MASTERY_EXP);

	return static_cast<uint32_t>(total_exp);
}

bool CStarMapManager::IsNodeUnlocked(const uint8_t* active_nodes, uint16_t node_id) const
{
	if (!active_nodes || node_id < 1 || node_id > STARMAP_MAX_NODES)
		return false;

	uint16_t idx = node_id - 1;
	uint8_t byte_idx = idx / 8;
	uint8_t bit_idx = idx % 8;
	return (active_nodes[byte_idx] & (1 << bit_idx)) != 0;
}

void CStarMapManager::SetNodeUnlocked(uint8_t* active_nodes, uint16_t node_id, bool unlocked) const
{
	if (!active_nodes || node_id < 1 || node_id > STARMAP_MAX_NODES)
		return;

	uint16_t idx = node_id - 1;
	uint8_t byte_idx = idx / 8;
	uint8_t bit_idx = idx % 8;
	if (unlocked)
		active_nodes[byte_idx] |= (1 << bit_idx);
	else
		active_nodes[byte_idx] &= ~(1 << bit_idx);
}

bool CStarMapManager::CanUnlockNode(LPCHARACTER ch, uint16_t node_id) const
{
	if (!ch)
		return false;

	const TStarMapNode* pNode = GetNode(node_id);
	if (!pNode)
		return false;

	const TStarMapData& data = ch->GetStarMapData();

	// Already unlocked
	if (IsNodeUnlocked(data.active_nodes, node_id))
		return false;

	// Check points
	uint16_t available = GetAvailablePoints(ch);
	if (available < pNode->cost)
		return false;

	// Check parent requirement
	if (pNode->parent_id > 0 && !IsNodeUnlocked(data.active_nodes, pNode->parent_id))
		return false;

	// Keystone mutual exclusivity checks
	if (pNode->tier == 3)
	{
		uint16_t rival = GetExclusiveKeystone(node_id);
		if (rival && IsNodeUnlocked(data.active_nodes, rival))
			return false;
	}

	return true;
}

uint16_t CStarMapManager::GetExclusiveKeystone(uint16_t node_id) const
{
	// Each constellation ends with two keystones (39/40, 79/80, 119/120, 159/160) that exclude each other.
	switch (node_id)
	{
		case 39:  return 40;
		case 40:  return 39;
		case 79:  return 80;
		case 80:  return 79;
		case 119: return 120;
		case 120: return 119;
		case 159: return 160;
		case 160: return 159;
		default:  return 0;
	}
}

bool CStarMapManager::Sanitize(TStarMapData& data, uint16_t mastery_level) const
{
	bool changed = false;

	for (uint16_t id = 1; id <= STARMAP_MAX_NODES; ++id)
	{
		if (GetNode(id))
			continue;

		if (IsNodeUnlocked(data.active_nodes, id))
		{
			SetNodeUnlocked(data.active_nodes, id, false);
			changed = true;
		}

		for (uint8_t slot = 0; slot < STARMAP_BUILD_SLOTS; ++slot)
		{
			if (IsNodeUnlocked(data.build_slots[slot], id))
			{
				SetNodeUnlocked(data.build_slots[slot], id, false);
				changed = true;
			}
		}
	}

	bool valid = CalculateSpentPoints(data.active_nodes) <= GetTotalPointsEarned(mastery_level);

	for (const auto& pair : m_nodes)
	{
		if (!valid)
			break;

		if (!IsNodeUnlocked(data.active_nodes, pair.first))
			continue;

		const TStarMapNode& node = pair.second;
		if (node.parent_id > 0 && !IsNodeUnlocked(data.active_nodes, node.parent_id))
			valid = false;

		uint16_t rival = GetExclusiveKeystone(pair.first);
		if (node.tier == 3 && rival && IsNodeUnlocked(data.active_nodes, rival))
			valid = false;
	}

	if (!valid)
	{
		memset(data.active_nodes, 0, sizeof(data.active_nodes));
		changed = true;
	}

	return changed;
}

bool CStarMapManager::UnlockNode(LPCHARACTER ch, uint16_t node_id)
{
	if (!ch)
		return false;

	if (!CanUnlockNode(ch, node_id))
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu düğümü açmak için gereken şartları sağlamıyorsunuz.");
		return false;
	}

	const TStarMapNode* pNode = GetNode(node_id);
	if (!pNode)
		return false;

	TStarMapData data = ch->GetStarMapData();
	SetNodeUnlocked(data.active_nodes, node_id, true);
	ch->SetStarMapData(data);

	// Update points and recalculate character stats
	ch->ComputePoints();
	ch->PointChange(POINT_STAR_POINTS, 0);

	SendStarMapInfo(ch);
	ch->ChatPacket(CHAT_TYPE_INFO, "%s düğümü başarıyla açıldı!", pNode->name.c_str());
	return true;
}

bool CStarMapManager::Respec(LPCHARACTER ch)
{
	if (!ch)
		return false;

	TStarMapData data = ch->GetStarMapData();
	uint16_t spent = CalculateSpentPoints(data.active_nodes);
	if (spent == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Sıfırlanacak aktif düğüm bulunmuyor.");
		return false;
	}

	// First 3 free, subsequent cost 50M Yang
	if (data.respec_count >= 3)
	{
		constexpr int32_t RESPEC_COST = 50000000;
		if (ch->GetGold() < RESPEC_COST)
		{
			ch->ChatPacket(CHAT_TYPE_INFO, "Sıfırlama için %d Yang gerekiyor.", RESPEC_COST);
			return false;
		}
		ch->PointChange(POINT_GOLD, -RESPEC_COST);
	}

	data.respec_count++;
	memset(data.active_nodes, 0, sizeof(data.active_nodes));
	ch->SetStarMapData(data);

	ch->ComputePoints();
	ch->PointChange(POINT_STAR_POINTS, 0);

	SendStarMapInfo(ch);
	ch->ChatPacket(CHAT_TYPE_INFO, "Yıldız Haritası başarıyla sıfırlandı. Harcanan tüm puanlar iade edildi.");
	return true;
}

bool CStarMapManager::SaveBuild(LPCHARACTER ch, uint8_t slot)
{
	if (!ch || slot >= STARMAP_BUILD_SLOTS)
		return false;

	TStarMapData data = ch->GetStarMapData();
	memcpy(data.build_slots[slot], data.active_nodes, sizeof(data.active_nodes));
	ch->SetStarMapData(data);

	SendStarMapInfo(ch);
	ch->ChatPacket(CHAT_TYPE_INFO, "Yıldız Haritası dizilimi Slot %u'e kaydedildi.", slot + 1);
	return true;
}

bool CStarMapManager::LoadBuild(LPCHARACTER ch, uint8_t slot)
{
	if (!ch || slot >= STARMAP_BUILD_SLOTS)
		return false;

	TStarMapData data = ch->GetStarMapData();
	uint16_t cost = CalculateSpentPoints(data.build_slots[slot]);
	uint16_t total = GetTotalPointsEarned(ch->GetPoint(POINT_MASTERY_LEVEL));

	if (cost > total)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu dizilimi yüklemek için yeterli Ustalık Puanınız yok (%u / %u).", total, cost);
		return false;
	}

	memcpy(data.active_nodes, data.build_slots[slot], sizeof(data.active_nodes));
	ch->SetStarMapData(data);

	ch->ComputePoints();
	ch->PointChange(POINT_STAR_POINTS, 0);

	SendStarMapInfo(ch);
	ch->ChatPacket(CHAT_TYPE_INFO, "Yıldız Haritası Slot %u dizilimi başarıyla uygulandı.", slot + 1);
	return true;
}

void CStarMapManager::ApplyBonuses(LPCHARACTER ch)
{
	if (!ch)
		return;

	const TStarMapData& data = ch->GetStarMapData();
	for (const auto& pair : m_nodes)
	{
		if (IsNodeUnlocked(data.active_nodes, pair.first))
		{
			const TStarMapNode& node = pair.second;
			if (node.apply_type1 != APPLY_NONE)
				ch->ApplyPoint(node.apply_type1, node.apply_value1);

			if (node.apply_type2 != APPLY_NONE)
				ch->ApplyPoint(node.apply_type2, node.apply_value2);
		}
	}
}

void CStarMapManager::SendStarMapInfo(LPCHARACTER ch)
{
	if (!ch || !ch->GetDesc())
		return;

	TPacketGCStarMapInfo pack;
	memset(&pack, 0, sizeof(pack));

	pack.header = GC::STARMAP;
	pack.length = sizeof(TPacketGCStarMapInfo);
	pack.subheader = STARMAP_GC_SUBHEADER_INFO;

	pack.mastery_level = static_cast<uint16_t>(ch->GetPoint(POINT_MASTERY_LEVEL));
	pack.mastery_exp = ch->GetPoint(POINT_MASTERY_EXP);
	pack.mastery_next_exp = GetMasteryNextExp(pack.mastery_level);
	pack.star_points = GetAvailablePoints(ch);

	const TStarMapData& data = ch->GetStarMapData();
	pack.respec_count = data.respec_count;
	memcpy(pack.active_nodes, data.active_nodes, sizeof(pack.active_nodes));
	memcpy(pack.build_slots, data.build_slots, sizeof(pack.build_slots));

	ch->GetDesc()->Packet(&pack, sizeof(pack));
}

void CStarMapManager::ProcessPacket(LPCHARACTER ch, const char* c_pData)
{
	if (!ch || !c_pData)
		return;

	const TPacketCGStarMap* p = reinterpret_cast<const TPacketCGStarMap*>(c_pData);
	switch (p->subheader)
	{
		case STARMAP_CG_SUBHEADER_UNLOCK:
			UnlockNode(ch, p->node_or_slot);
			break;

		case STARMAP_CG_SUBHEADER_RESPEC:
			Respec(ch);
			break;

		case STARMAP_CG_SUBHEADER_SAVE_BUILD:
			SaveBuild(ch, static_cast<uint8_t>(p->node_or_slot));
			break;

		case STARMAP_CG_SUBHEADER_LOAD_BUILD:
			LoadBuild(ch, static_cast<uint8_t>(p->node_or_slot));
			break;

		default:
			sys_err("CStarMapManager: Unknown subheader %u from character %s", p->subheader, ch->GetName());
			break;
	}
}

#endif // ENABLE_STARMAP_SYSTEM
