#include "stdafx.h"
#ifdef ENABLE_MARKET_HISTORY
#include "char.h"
#include "char_manager.h"
#include "db.h"
#include "desc.h"
#include "common/market_history.h"
// Pazar Aynası+ price history. The query runs on the async DB connection; the callback looks the
// character up again by PID, so a logout in between is harmless.
void CHARACTER::MarketHistoryRequest(const MarketHistory::Request& request)
{
	using namespace MarketHistory;
	if (!IsPC() || !GetDesc() || !Valid(request))
		return;
	const DWORD now = get_dword_time();
	if (m_marketHistoryAt && now - m_marketHistoryAt < RequestCooldownMs)
		return; // one query per second per player
	m_marketHistoryAt = now;
	const DWORD pid = GetPlayerID();
	const uint32_t sequence = request.sequence, vnum = request.vnum;
	const uint8_t days = request.days;
	DBManager::instance().FuncQuery([pid, sequence, vnum, days](SQLMsg* msg) {
		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid);
		if (!ch || !ch->GetDesc() || !msg || !msg->Get())
			return;
		std::vector<Sale> sales;
		MYSQL_ROW row;
		while (msg->Get()->pSQLResult && (row = mysql_fetch_row(msg->Get()->pSQLResult)))
		{
			Sale s;
			s.daysAgo = uint8_t(MIN(255, row[0] ? atoi(row[0]) : 255));
			s.unitPrice = row[1] ? strtoll(row[1], nullptr, 10) : 0;
			sales.push_back(s);
		}
		const std::vector<Day> summary = Summarize(sales, days);
		Result result{};
		result.sequence = sequence; result.vnum = vnum; result.days = days;
		result.count = uint8_t(MIN(size_t(MaxDays), summary.size()));
		for (uint8_t i = 0; i < result.count; ++i)
		{
			result.entries[i].daysAgo = summary[i].daysAgo;
			result.entries[i].volume = summary[i].volume;
			result.entries[i].median = summary[i].median;
		}
		ch->GetDesc()->Packet(&result, sizeof(result));
	}, "SELECT FLOOR((UNIX_TIMESTAMP()-sold_at)/86400), price DIV count FROM player.market_price_history "
	   "WHERE vnum=%u AND sold_at>=UNIX_TIMESTAMP()-%u*86400 ORDER BY sold_at DESC LIMIT %u", vnum, unsigned(days), RowLimit);
}
#endif
