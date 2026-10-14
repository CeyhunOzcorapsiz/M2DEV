#include "stdafx.h"
#ifdef ENABLE_SKILL_MARKS
#include "char.h"
#include "char_manager.h"
#include "db.h"
#include "desc.h"
#include "item.h"
#include "log.h"
#include "skill.h"
#include "questmanager.h"
#include "config.h"
#include "common/skill_marks.h"
// Hüner Damgaları (Revizyon 06). Marks live in memory while the character is online and are
// written as one idempotent upsert per change; costs are taken in the same server tick.
namespace {
void SendMark(LPCHARACTER ch, uint32_t sequence, uint8_t status, uint8_t skill, uint8_t choices)
{
	if (!ch->GetDesc())
		return;
	SkillMark::Info info{};
	info.sequence = sequence; info.status = status; info.skill = skill; info.choices = choices;
	ch->GetDesc()->Packet(&info, sizeof(info));
}
}

uint8_t CHARACTER::GetSkillMarks(uint32_t skill) const
{
	auto it = m_skillMarks.find(uint8_t(skill));
	return skill < 256 && it != m_skillMarks.end() ? it->second : 0;
}

void CHARACTER::LoadSkillMarks()
{
	if (!IsPC())
		return;
	m_skillMarks.clear();
	m_skillMarksLoaded = false;
	const DWORD pid = GetPlayerID();
	DBManager::instance().FuncQuery([pid](SQLMsg* msg) {
		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid);
		if (!ch || !msg || !msg->Get())
			return; // logged out meanwhile: the next login loads again
		ch->m_skillMarks.clear();
		MYSQL_ROW row;
		while (msg->Get()->pSQLResult && (row = mysql_fetch_row(msg->Get()->pSQLResult)))
		{
			const unsigned skill = row[0] ? unsigned(strtoul(row[0], nullptr, 10)) : 0;
			const unsigned choices = row[1] ? unsigned(strtoul(row[1], nullptr, 10)) : 0;
			if (!skill || skill > 255 || choices > 255 || !SkillMark::ValidChoices(uint8_t(choices)))
			{
				sys_err("SKILL_MARK %u: ignoring invalid row skill=%u choices=%u", pid, skill, choices);
				continue;
			}
			if (choices)
				ch->m_skillMarks[uint8_t(skill)] = uint8_t(choices);
		}
		ch->m_skillMarksLoaded = true;
		for (const auto& m : ch->m_skillMarks)
			SendMark(ch, 0, SkillMark::Ok, m.first, m.second);
	}, "SELECT skill_vnum, choices FROM player_skill_mark%s WHERE player_id=%u", get_table_postfix(), pid);
}

void CHARACTER::SkillMarkRequest(const SkillMark::Request& request)
{
	using namespace SkillMark;
	if (!IsPC() || !GetDesc() || !Valid(request))
		return;
	if (request.sequence <= m_skillMarkSequence)
		return; // a replayed packet is never charged twice
	m_skillMarkSequence = request.sequence;
	const uint8_t current = GetSkillMarks(request.skill);
	auto reply = [&](uint8_t status) { SendMark(this, request.sequence, status, request.skill, GetSkillMarks(request.skill)); };
	if (!m_skillMarksLoaded) { reply(NotLoaded); return; }
	if (IsDead() || IsStun() || !CanHandleItem() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() ||
		quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning())
	{
		reply(Busy);
		return;
	}
	CSkillProto* proto = CSkillManager::instance().Get(request.skill);
	if (!proto || !IS_SET(proto->dwFlag, SKILL_FLAG_ATTACK) || !GetSkillLevel(request.skill) || proto->dwType != DWORD(GetJob() + 1))
	{
		reply(NotAttackSkill);
		return;
	}
	if (GetSkillLevel(request.skill) < StageLevel[request.stage])
	{
		reply(StageLocked);
		return;
	}
	const uint8_t old = Get(current, request.stage);
	if (old == request.choice)
	{
		reply(Same);
		return;
	}
	const Option option = Options[request.stage][request.choice - 1];
	const uint32_t draft = DraftVnum(FamilyOf(option));
	const int64_t yang = old ? ChangeYang[request.stage] : SelectYang[request.stage];
	if (CountSpecifyItem(draft) < 1) { reply(NoDraft); return; }
	if (old && CountSpecifyItem(InkVnum) < 1) { reply(NoInk); return; }
	if (GetGold() < yang) { reply(NoYang); return; }
	// Everything is checked first, then taken, then the mark is written (K14: no failure state).
	if (!RemoveSpecifyItem(draft, 1) || (old && !RemoveSpecifyItem(InkVnum, 1)))
	{
		sys_err("SKILL_MARK %s: cost removal failed after the check (draft %u)", GetName(), draft);
		reply(NoDraft);
		return;
	}
	PointChange(POINT_GOLD, -int(yang), true);
	const uint8_t next = Set(current, request.stage, request.choice);
	m_skillMarks[request.skill] = next;
	DBManager::instance().Query("INSERT INTO player_skill_mark%s(player_id,skill_vnum,choices,updated_at) VALUES(%u,%u,%u,UNIX_TIMESTAMP()) "
		"ON DUPLICATE KEY UPDATE choices=VALUES(choices),updated_at=VALUES(updated_at)",
		get_table_postfix(), GetPlayerID(), unsigned(request.skill), unsigned(next));
	if (old)
	{
		// K21: changing a mark returns exactly half of the old draft's dust value.
#ifdef ENABLE_MAILBOX
		GiveItemOrMail(DustVnum, BYTE(DraftDust / 2), Mailbox::System);
#else
		AutoGiveItem(DustVnum, BYTE(DraftDust / 2));
#endif
	}
	char hint[64];
	snprintf(hint, sizeof(hint), "skill %u stage %u choice %u (was %u)", unsigned(request.skill), unsigned(request.stage), unsigned(request.choice), unsigned(old));
	LogManager::instance().CharLog(this, unsigned(yang), "SKILL_MARK", hint);
#ifdef ENABLE_ACHIEVEMENTS
	AchievementNote(Achievement::MarksStamped, 1);
#endif
	reply(Ok);
}
#endif
