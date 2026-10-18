#include "stdafx.h"

#ifdef ENABLE_BATTLE_PASS

#include <cstdio>
#include <ctime>
#include <sstream>
#include "battle_pass.h"
#include "char.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "utils.h"
#include "retired_content_policy.h"
#include "../common/mailbox.h"

namespace
{
	const char* const kSeasonPath = "conf/season_pass.txt";
	constexpr size_t kMaxTiers = 30;           // claim masks are 1 << tier in an int quest flag
	constexpr size_t kMaxMissions = 48;

	time_t LocalNow()
	{
		const time_t now = get_global_time();
		struct tm local{}, utc{};
#ifdef _WIN32
		localtime_s(&local, &now);
		gmtime_s(&utc, &now);
#else
		localtime_r(&now, &local);
		gmtime_r(&now, &utc);
#endif
		utc.tm_isdst = local.tm_isdst;
		return now + static_cast<time_t>(difftime(mktime(&local), mktime(&utc)));
	}

	// Days since 1970-01-01 for a civil date (proleptic Gregorian).
	long DaysFromCivil(int y, unsigned m, unsigned d)
	{
		y -= m <= 2;
		const long era = (y >= 0 ? y : y - 399) / 400;
		const unsigned yoe = static_cast<unsigned>(y - era * 400);
		const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
		const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
		return era * 146097 + static_cast<long>(doe) - 719468;
	}

	bool ParseDate(const std::string& text, time_t& out)
	{
		int y = 0;
		unsigned m = 0, d = 0;
		char tail = 0;
		if (std::sscanf(text.c_str(), "%d-%u-%u%c", &y, &m, &d, &tail) != 3 || y < 2020 || m < 1 || m > 12 || d < 1 || d > 31)
			return false;
		out = static_cast<time_t>(DaysFromCivil(y, m, d)) * 86400;
		return true;
	}

	std::vector<std::string> Split(const std::string& line)
	{
		std::vector<std::string> cols;
		std::stringstream stream(line);
		std::string col;
		while (std::getline(stream, col, '\t'))
			cols.push_back(col);
		return cols;
	}

	bool ParseUnsigned(const std::string& text, unsigned long& out)
	{
		char tail = 0;
		return std::sscanf(text.c_str(), "%lu%c", &out, &tail) == 1;
	}

	const char* MissionTypeName(BYTE type)
	{
		switch (type)
		{
			case BP_MISSION_MONSTER: return "monster";
			case BP_MISSION_STONE: return "stone";
			case BP_MISSION_BOSS: return "boss";
			case BP_MISSION_SWITCH: return "switch";
			case BP_MISSION_REFINE: return "refine";
			case BP_MISSION_BIOLOGIST: return "biologist";
			default: return nullptr;
		}
	}
}

CBattlePassManager::CBattlePassManager() : m_seasonId(0), m_seasonStart(0), m_seasonEnd(0)
{
	Initialize();
}

CBattlePassManager::~CBattlePassManager()
{
	m_vecMissions.clear();
	m_vecTiers.clear();
}

void CBattlePassManager::Initialize()
{
	std::string error;
	if (!Load(kSeasonPath, error))
		sys_err("SEASON_PASS: %s; the season pass is closed until the file is fixed", error.c_str());
}

// season <id> <start YYYY-MM-DD> <end YYYY-MM-DD> <name_tr>
// tier <n> <cumulative exp> <vnum> <count>
// mission <id> <season|daily|weekly> <monster|stone|boss|switch|refine|biologist> <target> <exp> <name_tr>
bool CBattlePassManager::Load(const char* path, std::string& error)
{
	m_vecMissions.clear();
	m_vecTiers.clear();
	m_seasonId = 0;
	FILE* fp = fopen(path, "r");
	if (!fp)
	{
		error = std::string("missing ") + path;
		return false;
	}
	std::vector<TBattlePassMission> missions;
	std::vector<TBattlePassTier> tiers;
	int seasonId = 0;
	time_t start = 0, end = 0;
	std::string seasonName;
	char buf[512];
	int lineNo = 0;
	auto fail = [&](const std::string& why) {
		error = std::string(path) + ":" + std::to_string(lineNo) + ": " + why;
		fclose(fp);
		return false;
	};
	while (fgets(buf, sizeof(buf), fp))
	{
		++lineNo;
		std::string line(buf);
		while (!line.empty() && (line.back() == '\n' || line.back() == '\r'))
			line.pop_back();
		if (line.size() >= 3 && static_cast<unsigned char>(line[0]) == 0xEF && static_cast<unsigned char>(line[1]) == 0xBB && static_cast<unsigned char>(line[2]) == 0xBF)
			line.erase(0, 3);
		if (line.empty() || line[0] == '#')
			continue;
		const std::vector<std::string> c = Split(line);
		unsigned long a = 0, b = 0, v = 0, n = 0;
		if (c[0] == "season")
		{
			if (c.size() != 5 || !ParseUnsigned(c[1], a) || a == 0 || a > 100000 || !ParseDate(c[2], start) || !ParseDate(c[3], end) || start >= end || c[4].empty())
				return fail("season <id> <start> <end> <name>");
			seasonId = static_cast<int>(a);
			seasonName = c[4];
		}
		else if (c[0] == "tier")
		{
			if (c.size() != 5 || !ParseUnsigned(c[1], a) || !ParseUnsigned(c[2], b) || !ParseUnsigned(c[3], v) || !ParseUnsigned(c[4], n))
				return fail("tier <n> <exp> <vnum> <count>");
			if (a != tiers.size() + 1 || a > kMaxTiers || b == 0 || (!tiers.empty() && b <= tiers.back().dwReqExp) || n == 0 || n > 200)
				return fail("tiers must be numbered 1.., exp strictly rising, count 1..200");
			if (RetiredContent::ItemVnum(static_cast<uint32_t>(v)))
				return fail("retired item " + c[3]);
			tiers.push_back({ static_cast<BYTE>(a), static_cast<DWORD>(b), static_cast<DWORD>(v), static_cast<WORD>(n) });
		}
		else if (c[0] == "mission")
		{
			if (c.size() != 7 || !ParseUnsigned(c[1], a) || a == 0 || a > 255 || !ParseUnsigned(c[4], b) || b == 0 || !ParseUnsigned(c[5], v) || v == 0 || v > 100000 || c[6].empty())
				return fail("mission <id> <period> <type> <target> <exp> <name>");
			BYTE period = c[2] == "season" ? BP_PERIOD_SEASON : c[2] == "daily" ? BP_PERIOD_DAILY : c[2] == "weekly" ? BP_PERIOD_WEEKLY : 0xFF;
			BYTE type = 0;
			for (BYTE t = BP_MISSION_MONSTER; t < BP_MISSION_MAX; ++t)
				if (MissionTypeName(t) && c[3] == MissionTypeName(t))
					type = t;
			if (period == 0xFF || type == 0)
				return fail("unknown period or mission type");
			for (const auto& m : missions)
				if (m.bId == a)
					return fail("duplicate mission id");
			std::string name = c[6];
			for (char& ch : name)
				if (ch == ' ')
					ch = '_';
			missions.push_back({ static_cast<BYTE>(a), type, period, name, static_cast<DWORD>(b), static_cast<DWORD>(v) });
		}
		else
			return fail("unknown row " + c[0]);
	}
	fclose(fp);
	if (!seasonId || tiers.empty() || missions.empty() || missions.size() > kMaxMissions)
	{
		error = std::string(path) + ": needs a season row, tiers and 1..48 missions";
		return false;
	}
	m_vecMissions.swap(missions);
	m_vecTiers.swap(tiers);
	m_seasonId = seasonId;
	m_seasonStart = start;
	m_seasonEnd = end;
	m_seasonNameTr = seasonName;
	sys_log(0, "SEASON_PASS: season %d, %u tiers, %u missions", m_seasonId, static_cast<unsigned>(m_vecTiers.size()), static_cast<unsigned>(m_vecMissions.size()));
	return true;
}

bool CBattlePassManager::IsSeasonActive() const
{
	if (!m_seasonId)
		return false;
	const time_t now = LocalNow();
	return now >= m_seasonStart && now < m_seasonEnd;
}

const TBattlePassMission* CBattlePassManager::GetMission(BYTE bId) const
{
	for (const auto& m : m_vecMissions)
		if (m.bId == bId)
			return &m;
	return nullptr;
}

const TBattlePassTier* CBattlePassManager::GetTier(BYTE bTier) const
{
	for (const auto& t : m_vecTiers)
		if (t.bTier == bTier)
			return &t;
	return nullptr;
}

int CBattlePassManager::PeriodStamp(BYTE period) const
{
	const time_t now = LocalNow();
	switch (period)
	{
		case BP_PERIOD_DAILY: return DayIndex(now);
		case BP_PERIOD_WEEKLY: return WeekIndex(now);
		default: return m_seasonId;
	}
}

// A new season id clears the character's whole track before anything else reads it.
void CBattlePassManager::EnsureSeason(LPCHARACTER ch)
{
	if (!m_seasonId || ch->GetQuestFlag("bp.season") == m_seasonId)
		return;
	ch->SetQuestFlag("bp.season", m_seasonId);
	ch->SetQuestFlag("bp.tier", 0);
	ch->SetQuestFlag("bp.exp", 0);
	ch->SetQuestFlag("bp.claim_free", 0);
	ch->SetQuestFlag("bp.claim_prem", 0);
	for (const auto& m : m_vecMissions)
	{
		char flag[32];
		snprintf(flag, sizeof(flag), "bp.m_%d", m.bId);
		ch->SetQuestFlag(flag, 0);
		snprintf(flag, sizeof(flag), "bp.p_%d", m.bId);
		ch->SetQuestFlag(flag, PeriodStamp(m.bPeriod));
	}
}

// Progress of the current period; a daily or weekly mission starts over in a new period.
int CBattlePassManager::MissionProgress(LPCHARACTER ch, const TBattlePassMission& m)
{
	char flag[32];
	snprintf(flag, sizeof(flag), "bp.p_%d", m.bId);
	const int stamp = PeriodStamp(m.bPeriod);
	char progressFlag[32];
	snprintf(progressFlag, sizeof(progressFlag), "bp.m_%d", m.bId);
	if (ch->GetQuestFlag(flag) != stamp)
	{
		ch->SetQuestFlag(flag, stamp);
		ch->SetQuestFlag(progressFlag, 0);
		return 0;
	}
	return ch->GetQuestFlag(progressFlag);
}

void CBattlePassManager::TriggerProgress(LPCHARACTER ch, BYTE bType, DWORD dwAmount)
{
	if (!ch || !ch->IsPC() || !IsSeasonActive() || !dwAmount)
		return;
	EnsureSeason(ch);

	bool completed = false;
	for (const auto& m : m_vecMissions)
	{
		if (m.bType != bType)
			continue;
		const int before = MissionProgress(ch, m);
		if ((DWORD)before >= m.dwTargetCount)
			continue;
		const DWORD after = MIN(m.dwTargetCount, (DWORD)before + dwAmount);
		char flag[32];
		snprintf(flag, sizeof(flag), "bp.m_%d", m.bId);
		ch->SetQuestFlag(flag, (int)after);
		// Only the changed mission goes out; a kill must not resend the whole season.
		ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassMission %d %u %u %u %d %s", m.bId, after, m.dwTargetCount, m.dwExpReward, m.bPeriod, m.strName.c_str());

		if (after >= m.dwTargetCount)
		{
			const int curExp = ch->GetQuestFlag("bp.exp") + (int)m.dwExpReward;
			ch->SetQuestFlag("bp.exp", curExp);
			BYTE tier = 0;
			for (const auto& t : m_vecTiers)
				if ((DWORD)curExp >= t.dwReqExp)
					tier = t.bTier;
			ch->SetQuestFlag("bp.tier", tier);
#ifdef ENABLE_TITLES
			// Reaching the last tier of a season earns that season's title (if the catalog has one).
			if (!m_vecTiers.empty() && tier == m_vecTiers.back().bTier)
				ch->TitleGrant(("title.season" + std::to_string(m_seasonId)).c_str());
#endif
			ch->ChatPacket(CHAT_TYPE_INFO, "[Sezon Yolculugu] Gorev tamamlandi: +%u sezon puani.", m.dwExpReward);
			ch->EffectPacket(SE_SUCCESS);
			completed = true;
		}
	}
	if (completed)
		ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassSummary %d %d 0 %d 0", ch->GetQuestFlag("bp.tier"), ch->GetQuestFlag("bp.exp"), ch->GetQuestFlag("bp.claim_free"));
}

void CBattlePassManager::SendBattlePassInfo(LPCHARACTER ch)
{
	if (!ch)
		return;
	if (!m_seasonId)
	{
		ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassSeason 0 0 0");
		return;
	}
	EnsureSeason(ch);
	const time_t now = LocalNow();
	const int daysLeft = now < m_seasonEnd ? static_cast<int>((m_seasonEnd - now + 86399) / 86400) : 0;
	ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassSeason %d %d %d", m_seasonId, IsSeasonActive() ? 1 : 0, daysLeft);
	for (const auto& t : m_vecTiers)
		ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassTier %d %u %u %u", t.bTier, t.dwReqExp, t.dwFreeItemVnum, t.wFreeItemCount);
	ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassSummary %d %d 0 %d 0", ch->GetQuestFlag("bp.tier"), ch->GetQuestFlag("bp.exp"), ch->GetQuestFlag("bp.claim_free"));
	for (const auto& m : m_vecMissions)
	{
		const int progress = MissionProgress(ch, m);
		ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassMission %d %d %u %u %d %s", m.bId, progress, m.dwTargetCount, m.dwExpReward, m.bPeriod, m.strName.c_str());
	}
}

// The claim bit is written before the reward leaves, so a repeated request finds it set.
bool CBattlePassManager::DeliverTier(LPCHARACTER ch, const TBattlePassTier& tier)
{
	if (!ITEM_MANAGER::instance().GetTable(tier.dwFreeItemVnum))
	{
		sys_err("SEASON_PASS: tier %u reward %u does not exist", tier.bTier, tier.dwFreeItemVnum);
		return false;
	}
	const int mask = ch->GetQuestFlag("bp.claim_free");
	if (mask & (1 << tier.bTier))
		return false;
	ch->SetQuestFlag("bp.claim_free", mask | (1 << tier.bTier));
#ifdef ENABLE_MAILBOX
	ch->GiveItemOrMail(tier.dwFreeItemVnum, static_cast<BYTE>(tier.wFreeItemCount), Mailbox::BattlePass);
#else
	ch->AutoGiveItem(tier.dwFreeItemVnum, tier.wFreeItemCount);
#endif
	LogManager::instance().CharLog(ch, tier.dwFreeItemVnum, "SEASON_PASS", ("tier " + std::to_string(tier.bTier)).c_str());
	return true;
}

void CBattlePassManager::ClaimReward(LPCHARACTER ch, BYTE bTier, bool bIsPremium)
{
	if (!ch)
		return;
	if (bIsPremium)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Sezon Yolculugu tamamen ucretsizdir; ayri bir premium hat yoktur.");
		return;
	}
	if (!IsSeasonActive())
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Su an aktif bir sezon yok.");
		return;
	}
	EnsureSeason(ch);
	const TBattlePassTier* pTier = GetTier(bTier);
	if (!pTier)
		return;
	if (ch->GetQuestFlag("bp.tier") < bTier)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu kademeye henuz ulasmadin.");
		return;
	}
	if (!DeliverTier(ch, *pTier))
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu odul zaten alinmis.");
		return;
	}
	ch->ChatPacket(CHAT_TYPE_INFO, "[Sezon Yolculugu] Kademe %d odulun verildi.", bTier);
	ch->EffectPacket(SE_SUCCESS);
	SendBattlePassInfo(ch);
}

void CBattlePassManager::ClaimAllRewards(LPCHARACTER ch)
{
	if (!ch || !IsSeasonActive())
		return;
	EnsureSeason(ch);
	const int curTier = ch->GetQuestFlag("bp.tier");
	int claimed = 0;
	for (const auto& t : m_vecTiers)
		if (t.bTier <= curTier && DeliverTier(ch, t))
			++claimed;
	if (claimed)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "[Sezon Yolculugu] %d odul verildi; sigmayanlar Posta Kutusunda.", claimed);
		ch->EffectPacket(SE_SUCCESS);
	}
	else
		ch->ChatPacket(CHAT_TYPE_INFO, "Alinabilecek yeni bir odul yok.");
	SendBattlePassInfo(ch);
}

void CBattlePassManager::ActivatePremium(LPCHARACTER ch)
{
	if (ch)
		ch->ChatPacket(CHAT_TYPE_INFO, "Sezon Yolculugu tamamen ucretsizdir; ayri bir premium hat yoktur.");
}

#endif
