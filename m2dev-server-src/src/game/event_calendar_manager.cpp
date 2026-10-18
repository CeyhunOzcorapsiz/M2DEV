#include "stdafx.h"
#ifdef ENABLE_EVENT_CALENDAR
#include <cstdio>
#include <ctime>
#include <sstream>
#include "event_calendar_manager.h"
#include "config.h"
#include "char.h"
#include "cmd.h"
#include "desc.h"
#include "priv_manager.h"
#include "buffer_manager.h"
#include "utils.h"
#include "ox_director.h"
#include "questmanager.h"
#include "../common/length.h"

namespace
{
	const char* const kDefaultPath = "conf/event_calendar.txt";

	EVENTINFO(event_calendar_tick_info)
	{
	};

	EVENTFUNC(event_calendar_tick)
	{
		CEventCalendarManager::instance().Tick();
		return PASSES_PER_SEC(30);
	}

	int16_t LocalUtcOffsetMinutes(time_t now)
	{
		struct tm local{}, utc{};
#ifdef _WIN32
		localtime_s(&local, &now);
		gmtime_s(&utc, &now);
#else
		localtime_r(&now, &local);
		gmtime_r(&now, &utc);
#endif
		utc.tm_isdst = local.tm_isdst;
		return static_cast<int16_t>(difftime(mktime(&local), mktime(&utc)) / 60);
	}

	struct tm LocalTime(time_t now)
	{
		struct tm local{};
#ifdef _WIN32
		localtime_s(&local, &now);
#else
		localtime_r(&now, &local);
#endif
		return local;
	}
}

CEventCalendarManager::CEventCalendarManager() : m_path(kDefaultPath), m_tick(nullptr)
{
	std::string error;
	if (!Load(kDefaultPath, error))
		sys_err("EVENT_CALENDAR: %s", error.c_str());
}

CEventCalendarManager::~CEventCalendarManager()
{
	// The event system is torn down with the core; the tick event is not cancelled here.
	m_tick = nullptr;
}

uint8_t CEventCalendarManager::PrivType(uint8_t kind)
{
	switch (kind)
	{
		case EventCalendar::Exp: return PRIV_EXP_PCT;
		case EventCalendar::Drop: return PRIV_ITEM_DROP;
		case EventCalendar::Gold: return PRIV_GOLD_DROP;
		default: return PRIV_NONE;
	}
}

// Line format (tab separated): id weekday start end kind value title_tr title_en
// weekday: 1 Monday .. 7 Sunday, start/end: HH:MM, kind: exp|drop|gold, value: percent.
bool CEventCalendarManager::ParseLine(const std::string& line, EventCalendar::Entry& out, std::string& error)
{
	std::vector<std::string> cols;
	std::stringstream stream(line);
	std::string col;
	while (std::getline(stream, col, '\t'))
		cols.push_back(col);
	if (cols.size() != 8)
	{
		error = "expected 8 tab-separated columns";
		return false;
	}

	auto parseClock = [](const std::string& text, uint16_t& minute) {
		unsigned h = 0, m = 0;
		char tail = 0;
		if (std::sscanf(text.c_str(), "%u:%u%c", &h, &m, &tail) != 2 || m > 59 || h > 24 || (h == 24 && m != 0))
			return false;
		minute = static_cast<uint16_t>(h * 60 + m);
		return true;
	};

	EventCalendar::Entry e{};
	unsigned id = 0, weekday = 0, value = 0;
	char tail = 0;
	if (std::sscanf(cols[0].c_str(), "%u%c", &id, &tail) != 1 || id == 0 || id > 65535)
	{
		error = "bad id";
		return false;
	}
	if (std::sscanf(cols[1].c_str(), "%u%c", &weekday, &tail) != 1 || weekday < 1 || weekday > 7)
	{
		error = "weekday must be 1..7";
		return false;
	}
	if (!parseClock(cols[2], e.startMin) || !parseClock(cols[3], e.endMin))
	{
		error = "time must be HH:MM";
		return false;
	}
	if (cols[4] == "exp") e.kind = EventCalendar::Exp;
	else if (cols[4] == "drop") e.kind = EventCalendar::Drop;
	else if (cols[4] == "gold") e.kind = EventCalendar::Gold;
	else if (cols[4] == "ox") e.kind = EventCalendar::Ox;
	else
	{
		error = "kind must be exp, drop, gold or ox";
		return false;
	}
	if (std::sscanf(cols[5].c_str(), "%u%c", &value, &tail) != 1 || value > EventCalendar::MaxValue)
	{
		error = "bad value";
		return false;
	}
	if (cols[6].empty() || cols[6].size() >= EventCalendar::TitleLen || cols[7].empty() || cols[7].size() >= EventCalendar::TitleLen)
	{
		error = "titles must be 1..47 bytes";
		return false;
	}
	e.id = static_cast<uint16_t>(id);
	e.weekday = static_cast<uint8_t>(weekday - 1);
	e.value = static_cast<uint16_t>(value);
	EventCalendar::CopyTitle(e.titleTr, cols[6].c_str());
	EventCalendar::CopyTitle(e.titleEn, cols[7].c_str());
	if (!EventCalendar::ValidEntry(e))
	{
		error = "entry out of range (start < end, value 1..300)";
		return false;
	}
	out = e;
	return true;
}

bool CEventCalendarManager::Load(const char* path, std::string& error)
{
	FILE* fp = fopen(path, "r");
	if (!fp)
	{
		// No file means no scheduled events; that is a valid setup.
		m_entries.clear();
		m_grantedUntil.clear();
		m_path = path;
		return true;
	}

	std::vector<EventCalendar::Entry> entries;
	char buf[512];
	int lineNo = 0;
	bool ok = true;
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

		EventCalendar::Entry e{};
		std::string reason;
		if (!ParseLine(line, e, reason))
		{
			error = std::string(path) + ":" + std::to_string(lineNo) + ": " + reason;
			ok = false;
			break;
		}
		for (const auto& other : entries)
		{
			if (other.id == e.id || EventCalendar::Overlaps(other, e))
			{
				error = std::string(path) + ":" + std::to_string(lineNo) + ": duplicate id or overlapping " + "entry of the same kind";
				ok = false;
				break;
			}
		}
		if (!ok)
			break;
		if (entries.size() >= EventCalendar::MaxEntries)
		{
			error = std::string(path) + ": more than 32 entries";
			ok = false;
			break;
		}
		entries.push_back(e);
	}
	fclose(fp);

	if (!ok)
		return false;
	m_entries.swap(entries);
	m_grantedUntil.assign(m_entries.size(), 0);
	m_path = path;
	sys_log(0, "EVENT_CALENDAR: %u entries loaded from %s", static_cast<unsigned>(m_entries.size()), path);
	return true;
}

bool CEventCalendarManager::Reload(std::string& error)
{
	return Load(m_path.c_str(), error);
}

void CEventCalendarManager::StartScheduler()
{
	// Channel 1 schedules for the whole server; repeated grants from several cores would be
	// identical (same value and end time), so this only avoids redundant db traffic.
	if (g_bAuthServer || g_bChannel != 1 || m_tick)
		return;
	event_calendar_tick_info* info = AllocEventInfo<event_calendar_tick_info>();
	m_tick = event_create(event_calendar_tick, info, PASSES_PER_SEC(5));
	sys_log(0, "EVENT_CALENDAR: scheduler started");
}

void CEventCalendarManager::Tick()
{
	const time_t now = get_global_time();
	const struct tm local = LocalTime(now);
	const uint8_t weekday = EventCalendar::WeekdayFromTm(local.tm_wday);
	const uint16_t minute = static_cast<uint16_t>(local.tm_hour * 60 + local.tm_min);

	// The whole server shares one sky; a GM can hold it with the day_manual flag.
	quest::CQuestManager& quests = quest::CQuestManager::instance();
	if (!quests.GetEventFlag("day_manual"))
	{
		const int night = EventCalendar::IsNight(minute) ? 1 : 0;
		if (quests.GetEventFlag("day") != night)
			quests.RequestSetEventFlag("day", night);
	}

	for (size_t i = 0; i < m_entries.size(); ++i)
	{
		const EventCalendar::Entry& e = m_entries[i];
		const uint32_t remaining = EventCalendar::RemainingSec(e, weekday, minute, static_cast<uint8_t>(local.tm_sec));
		if (!remaining)
			continue;
		const int64_t endsAt = static_cast<int64_t>(now) + remaining;
		// One grant per occurrence; a restart re-grants the same value and end time (idempotent).
		if (m_grantedUntil[i] >= endsAt - 60)
			continue;
		m_grantedUntil[i] = endsAt;
		if (e.kind == EventCalendar::Ox)
		{
			std::string reason;
			if (!COxDirector::instance().Start(e.value, reason))
				sys_log(0, "EVENT_CALENDAR: entry %u OX not started: %s", e.id, reason.c_str());
			continue;
		}
		CPrivManager::instance().RequestGiveEmpirePriv(0, PrivType(e.kind), e.value, remaining);
		sys_log(0, "EVENT_CALENDAR: entry %u granted kind %u +%u%% for %u s", e.id, e.kind, e.value, remaining);
	}
}

ACMD(do_event_calendar_reload)
{
	std::string error;
	if (CEventCalendarManager::instance().Reload(error))
		ch->ChatPacket(CHAT_TYPE_INFO, "Etkinlik takvimi yeniden yuklendi: %u kayit.", static_cast<unsigned>(CEventCalendarManager::instance().Entries().size()));
	else
		ch->ChatPacket(CHAT_TYPE_INFO, "Etkinlik takvimi yuklenemedi, eski program korundu: %s", error.c_str());
}

bool CEventCalendarManager::AllowRequest(DWORD pid, DWORD nowMs)
{
	if (m_lastRequest.size() > 20000)
		m_lastRequest.clear();
	auto it = m_lastRequest.find(pid);
	if (it != m_lastRequest.end() && nowMs - it->second < 1000)
		return false;
	m_lastRequest[pid] = nowMs;
	return true;
}

void CEventCalendarManager::SendTo(LPCHARACTER ch, uint32_t sequence)
{
	if (!ch || !ch->GetDesc())
		return;

	const time_t now = get_global_time();
	EventCalendar::GCHead head{};
	head.sequence = sequence;
	head.serverTime = static_cast<int64_t>(now);
	head.utcOffsetMin = LocalUtcOffsetMinutes(now);
	head.activeExp = static_cast<uint16_t>(MINMAX(0, CPrivManager::instance().GetPriv(ch, PRIV_EXP_PCT), 65535));
	head.activeDrop = static_cast<uint16_t>(MINMAX(0, CPrivManager::instance().GetPriv(ch, PRIV_ITEM_DROP), 65535));
	head.activeGold = static_cast<uint16_t>(MINMAX(0, CPrivManager::instance().GetPriv(ch, PRIV_GOLD_DROP), 65535));
	head.count = static_cast<uint8_t>(m_entries.size());
	head.length = static_cast<uint16_t>(sizeof(head) + m_entries.size() * sizeof(EventCalendar::Entry));

	TEMP_BUFFER buf(head.length);
	buf.write(&head, sizeof(head));
	if (!m_entries.empty())
		buf.write(m_entries.data(), static_cast<int>(m_entries.size() * sizeof(EventCalendar::Entry)));
	ch->GetDesc()->Packet(buf.read_peek(), buf.size());
}
#endif
