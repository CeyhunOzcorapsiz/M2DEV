#include "stdafx.h"
#ifdef ENABLE_TITLES
#include "char.h"
#include "desc.h"
#include "utils.h"
#include "common/titles.h"
// D2.1 Unvanlar. Ownership is recomputed from server state on every request (achievement
// counters, event flags), so a title can never be selected without being earned.
namespace {
const char* const SelectedFlag = "title.selected";
constexpr DWORD SelectCooldownMs = 2000;
}

uint32_t CHARACTER::TitleOwnedMask() const
{
	uint32_t counters[Achievement::CounterCount];
	for (uint8_t c = 0; c < Achievement::CounterCount; ++c)
		counters[c] = AchievementCounter(c);
	uint32_t owned = 0;
	for (const auto& def : Title::Table)
	{
		const bool earned = def.flag ? GetQuestFlag(def.flag) > 0 : Achievement::Reached(counters, def.achievement);
		if (earned)
			owned |= 1u << def.id;
	}
	return owned;
}

void CHARACTER::TitleBroadcast()
{
	Title::Tag tag{};
	tag.vid = GetVID();
	tag.title = m_titleId;
	PacketAround(&tag, sizeof(tag));
}

void CHARACTER::TitleSendList(uint32_t sequence)
{
	if (!GetDesc())
		return;
	Title::ListResult result{};
	result.sequence = sequence;
	result.owned = TitleOwnedMask();
	result.selected = m_titleId;
	GetDesc()->Packet(&result, sizeof(result));
}

void CHARACTER::TitleOnLogin()
{
	if (!IsPC())
		return;
	const int selected = GetQuestFlag(SelectedFlag);
	const Title::Def* def = selected > 0 && selected < 256 ? Title::Find(static_cast<uint8_t>(selected)) : nullptr;
	m_titleId = def && (TitleOwnedMask() & (1u << def->id)) ? def->id : 0;
	if (selected != m_titleId)
		SetQuestFlag(SelectedFlag, m_titleId);
	if (m_titleId)
		TitleBroadcast();
}

void CHARACTER::TitleRequest(const Title::Request& request)
{
	if (!IsPC() || !GetDesc() || !Title::Valid(request))
		return;
	if (request.action == Title::Select)
	{
		const DWORD now = get_dword_time();
		const bool owned = request.title == 0 || (TitleOwnedMask() & (1u << request.title));
		if (owned && request.title != m_titleId && now - m_titleChangedAt >= SelectCooldownMs)
		{
			m_titleChangedAt = now;
			m_titleId = request.title;
			SetQuestFlag(SelectedFlag, m_titleId);
			TitleBroadcast();
		}
	}
	TitleSendList(request.sequence);
}

void CHARACTER::TitleGrant(const char* flag)
{
	if (!IsPC() || !flag || GetQuestFlag(flag) > 0)
		return;
	SetQuestFlag(flag, 1);
	for (const auto& def : Title::Table)
		if (def.flag && !strcmp(def.flag, flag))
			ChatPacket(CHAT_TYPE_INFO, "Yeni unvan kazandin: %s. Sistem Merkezi > Unvanlar'dan secebilirsin.", def.nameTr);
}
#endif
