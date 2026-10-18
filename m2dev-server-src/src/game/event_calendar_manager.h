#pragma once
#ifdef ENABLE_EVENT_CALENDAR
#include <string>
#include <unordered_map>
#include <vector>
#include "../common/event_calendar.h"

// C4.1: loads share/conf/event_calendar.txt, answers the calendar window and, on the scheduler
// core, grants every running entry as an all-empire priv that ends with the entry.
class CEventCalendarManager : public singleton<CEventCalendarManager>
{
public:
	CEventCalendarManager();
	~CEventCalendarManager();

	// Reads and validates the schedule file; on any error the previous schedule is kept.
	bool Load(const char* path, std::string& error);
	bool Reload(std::string& error);
	void StartScheduler();
	void Tick();                    // grants entries that are running now (scheduler core only)
	void SendTo(LPCHARACTER ch, uint32_t sequence);
	// The window refreshes on demand; one answer per second per character is plenty.
	bool AllowRequest(DWORD pid, DWORD nowMs);

	const std::vector<EventCalendar::Entry>& Entries() const { return m_entries; }
	static uint8_t PrivType(uint8_t kind);
	// Parses one data line; false with a reason when the line is malformed.
	static bool ParseLine(const std::string& line, EventCalendar::Entry& out, std::string& error);

private:
	std::vector<EventCalendar::Entry> m_entries;
	std::vector<int64_t> m_grantedUntil;    // per entry: end time of the occurrence already granted
	std::string m_path;
	std::unordered_map<DWORD, DWORD> m_lastRequest;
	LPEVENT m_tick;
};
#endif
