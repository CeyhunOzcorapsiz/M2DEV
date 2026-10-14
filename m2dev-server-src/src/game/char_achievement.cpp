#include "stdafx.h"
#ifdef ENABLE_ACHIEVEMENTS
#include "char.h"
#include "desc.h"
#include "log.h"
#include "common/achievements.h"
#include <climits>
#include <string>
// Başarımlar (K26). Counters and the claimed mask are quest flags, so they travel with the
// character save (relog and channel change safe). Claiming marks the bit before paying.
namespace {
std::string CounterFlag(uint8_t c) { return "achv.c" + std::to_string(c); }
const char* const ClaimedFlag = "achv.claimed";
}

uint32_t CHARACTER::AchievementCounter(uint8_t counter) const
{
	const int v = GetQuestFlag(CounterFlag(counter));
	return v > 0 ? uint32_t(v) : 0;
}

void CHARACTER::SendAchievements(uint32_t sequence, uint8_t status)
{
	if (!GetDesc())
		return;
	Achievement::Info info{};
	info.sequence = sequence; info.status = status; info.claimed = uint32_t(GetQuestFlag(ClaimedFlag));
	for (uint8_t c = 0; c < Achievement::CounterCount; ++c)
		info.counters[c] = AchievementCounter(c);
	GetDesc()->Packet(&info, sizeof(info));
}

void CHARACTER::AchievementNote(uint8_t counter, uint32_t amount, bool absolute)
{
	using namespace Achievement;
	if (!IsPC() || counter >= CounterCount || !amount)
		return;
	uint32_t counters[CounterCount];
	for (uint8_t c = 0; c < CounterCount; ++c)
		counters[c] = AchievementCounter(c);
	const uint32_t before = counters[counter];
	const uint32_t after = absolute ? (amount > before ? amount : before) : Saturate(before, amount);
	if (after == before)
		return;
	counters[counter] = after > uint32_t(INT_MAX) ? uint32_t(INT_MAX) : after;
	SetQuestFlag(CounterFlag(counter), int(counters[counter]));
	for (uint8_t i = 0; i < Count; ++i)
		if (Table[i].counter == counter && before < Table[i].target && counters[counter] >= Table[i].target)
		{
			ChatPacket(CHAT_TYPE_INFO, "Basarim tamamlandi! Odulunu Rota Sozlesmeleri > Basarimlar panelinden al.");
			SendAchievements(0, Ok);
			break;
		}
}

void CHARACTER::AchievementRequest(const Achievement::Request& request)
{
	using namespace Achievement;
	if (!IsPC() || !GetDesc() || !Valid(request))
		return;
	if (request.sequence <= m_achievementSequence)
		return; // a replayed claim is never paid twice
	m_achievementSequence = request.sequence;
	if (request.action == List)
	{
		SendAchievements(request.sequence, Ok);
		return;
	}
	uint32_t counters[CounterCount];
	for (uint8_t c = 0; c < CounterCount; ++c)
		counters[c] = AchievementCounter(c);
	const uint32_t claimed = uint32_t(GetQuestFlag(ClaimedFlag));
	if (claimed & (1u << request.index)) { SendAchievements(request.sequence, Claimed); return; }
	if (!Reached(counters, request.index)) { SendAchievements(request.sequence, NotReached); return; }
	SetQuestFlag(ClaimedFlag, int(claimed | (1u << request.index))); // marked before the reward is given
	const Def& d = Table[request.index];
#ifdef ENABLE_MAILBOX
	GiveItemOrMail(d.rewardVnum, d.rewardCount, Mailbox::System);
#else
	AutoGiveItem(d.rewardVnum, d.rewardCount);
#endif
	LogManager::instance().CharLog(this, request.index, "ACHIEVEMENT_CLAIM", d.key);
	SendAchievements(request.sequence, Ok);
}
#endif
