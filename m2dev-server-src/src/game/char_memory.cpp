#include "stdafx.h"
#ifdef ENABLE_MEMORIES
#include "char.h"
#include "char_manager.h"
#include "affect.h"
#include "db.h"
#include "desc.h"
#include "log.h"
#include "party.h"
#include "questmanager.h"
#include "utils.h"
#include "common/memories.h"
#ifdef ENABLE_DUNGEON_FLOW
#include "dungeon.h"
#endif
#include <string>
// Hatıralar (K10/K22). Unlocks are account wide (player.account_memory, migration 017) and loaded
// asynchronously at login; the four worn slots are per character (quest flags). The passives are
// short refreshed affects, so turning the feature off leaves nothing behind for long.
static_assert(Memory::AttHuman == POINT_ATTBONUS_HUMAN && Memory::AttMonster == POINT_ATTBONUS_MONSTER && Memory::ResistFire == POINT_RESIST_FIRE &&
	Memory::ResistWind == POINT_RESIST_WIND && Memory::PoisonReduce == POINT_POISON_REDUCE && Memory::ResistNormal == POINT_RESIST_NORMAL_DAMAGE &&
	Memory::ResistIce == POINT_RESIST_ICE && Memory::ResistPenetrate == POINT_RESIST_PENETRATE, "Memory point ids drifted from EPointTypes");

namespace {
constexpr long RefreshSeconds = 3600;
std::string SlotFlag(uint8_t slot) { return std::string("memory.slot_") + char('0' + slot); }
}

uint8_t CHARACTER::MemorySlot(uint8_t slot) const
{
	const int v = GetQuestFlag(SlotFlag(slot)); // stored +1 so 0 means empty
	return v >= 1 && v <= Memory::Count ? uint8_t(v - 1) : Memory::NoMemory;
}

void CHARACTER::SendMemories(uint32_t sequence, uint8_t status)
{
	if (!GetDesc())
		return;
	Memory::Info info{};
	info.sequence = sequence; info.status = status; info.tiers = m_memoryTiers;
	for (uint8_t s = 0; s < Memory::Slots; ++s)
		info.slots[s] = MemorySlot(s);
	GetDesc()->Packet(&info, sizeof(info));
}

void CHARACTER::ApplyMemories()
{
	RemoveAffect(AFFECT_EMBLEM_MEMORY);
	if (!m_memoriesLoaded)
		return;
	for (uint8_t s = 0; s < Memory::Slots; ++s)
	{
		const uint8_t m = MemorySlot(s);
		const uint8_t tier = Memory::TierOf(m_memoryTiers, m);
		if (m == Memory::NoMemory || !tier)
			continue;
		const Memory::Def& d = Memory::Table[m];
		AddAffect(AFFECT_EMBLEM_MEMORY, d.pointA, d.valueA[tier - 1], 0, RefreshSeconds, 0, false);
		AddAffect(AFFECT_EMBLEM_MEMORY, d.pointB, d.valueB[tier - 1], 0, RefreshSeconds, 0, false);
	}
}

void CHARACTER::LoadMemories()
{
	if (!IsPC() || !GetDesc())
		return;
	m_memoriesLoaded = false;
	m_memoryTiers = 0;
	const DWORD pid = GetPlayerID(), account = GetDesc()->GetAccountTable().id;
	DBManager::instance().FuncQuery([pid](SQLMsg* msg) {
		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid);
		if (!ch || !msg || !msg->Get())
			return;
		uint32_t tiers = 0;
		MYSQL_ROW row;
		while (msg->Get()->pSQLResult && (row = mysql_fetch_row(msg->Get()->pSQLResult)))
		{
			const int m = row[0] ? atoi(row[0]) : -1, tier = row[1] ? atoi(row[1]) : 0;
			if (m >= 0 && m < Memory::Count && tier >= 1 && tier <= Memory::Tiers)
				tiers = Memory::WithTier(tiers, uint8_t(m), uint8_t(tier));
		}
		ch->m_memoryTiers = tiers;
		ch->m_memoriesLoaded = true;
		ch->ApplyMemories();
		ch->SendMemories(0, Memory::Ok);
	}, "SELECT memory_id, tier FROM player.account_memory WHERE account_id = %u", account);
}

void CHARACTER::MemoryOnBossKill(LPCHARACTER victim)
{
	if (!victim || victim->IsPC() || victim->GetMobRank() < MOB_RANK_BOSS)
		return;
	const uint8_t m = Memory::OfBoss(victim->GetRaceNum());
	struct Credit
	{
		LPCHARACTER victim; uint8_t memory;
		void operator()(LPCHARACTER c)
		{
			if (!c || !c->IsPC() || c->IsDead() || !c->GetDesc() || c->GetMapIndex() != victim->GetMapIndex() ||
				DISTANCE_APPROX(c->GetX() - victim->GetX(), c->GetY() - victim->GetY()) > 5000)
				return;
			// Keep the passives alive for active players (short affect, refreshed by play).
			if (CAffect* a = c->FindAffect(AFFECT_EMBLEM_MEMORY))
				if (a->lDuration < 600)
					c->ApplyMemories();
			// The tier is the dungeon's difficulty (K25): Normal outside dungeons and in Normal ones.
			uint8_t tier = 1;
#ifdef ENABLE_DUNGEON_FLOW
			if (victim->GetDungeon())
				tier = victim->GetDungeon()->GetDifficulty();
#endif
			if (memory == Memory::NoMemory || !c->m_memoriesLoaded || Memory::TierOf(c->m_memoryTiers, memory) >= tier)
				return;
			c->m_memoryTiers = Memory::WithTier(c->m_memoryTiers, memory, tier);
			DBManager::instance().Query("INSERT INTO player.account_memory (account_id, memory_id, tier, unlocked_at) VALUES (%u, %u, %u, UNIX_TIMESTAMP()) "
				"ON DUPLICATE KEY UPDATE tier = GREATEST(tier, %u)", c->GetDesc()->GetAccountTable().id, unsigned(memory), unsigned(tier), unsigned(tier));
			c->ApplyMemories();
			LogManager::instance().CharLog(c, memory, "MEMORY_UNLOCK", Memory::Table[memory].key);
#ifdef ENABLE_ACHIEVEMENTS
			{
				uint32_t unlocked = 0;
				for (uint8_t i = 0; i < Memory::Count; ++i)
					unlocked += Memory::TierOf(c->m_memoryTiers, i) ? 1 : 0;
				c->AchievementNote(Achievement::Memories, unlocked, true);
			}
#endif
			c->ChatPacket(CHAT_TYPE_INFO, tier > 1 ? "Hatira kademesi yukseldi!" : "Yeni Hatira acildi! Muhur Kasasi'ndaki Hatiralar panelinden takabilirsin.");
			c->SendMemories(0, Memory::Ok);
		}
	} credit{victim, m};
	if (GetParty())
		GetParty()->ForEachOnlineMember(credit);
	else
		credit(this);
}

void CHARACTER::MemoryRequest(const Memory::Request& request)
{
	using namespace Memory;
	if (!IsPC() || !GetDesc() || !Valid(request))
		return;
	if (request.sequence <= m_memorySequence)
		return;
	m_memorySequence = request.sequence;
	if (!m_memoriesLoaded) { SendMemories(request.sequence, NotLoaded); return; }
	if (request.action == List) { SendMemories(request.sequence, Ok); return; }
	if (IsDead() || GetExchange() || IsOpenSafebox() || GetMyShop() ||
		(GetLastAttackTime() && get_dword_time() - GetLastAttackTime() < 5000))
	{
		SendMemories(request.sequence, Busy);
		return;
	}
	if (request.action == Unequip)
		SetQuestFlag(SlotFlag(request.slot), 0);
	else
	{
		if (!TierOf(m_memoryTiers, request.memory)) { SendMemories(request.sequence, Locked); return; }
		for (uint8_t s = 0; s < Slots; ++s)
			if (s != request.slot && MemorySlot(s) == request.memory) { SendMemories(request.sequence, Duplicate); return; }
		SetQuestFlag(SlotFlag(request.slot), request.memory + 1);
	}
	ApplyMemories();
	SendMemories(request.sequence, Ok);
}
#endif
