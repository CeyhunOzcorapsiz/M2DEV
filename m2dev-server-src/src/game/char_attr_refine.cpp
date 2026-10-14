#include "stdafx.h"
#ifdef ENABLE_ATTR_REFINE
#include "char.h"
#include "char_manager.h"
#include "constants.h"
#include "db.h"
#include "desc.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "questmanager.h"
#include "common/attr_refine.h"
// Efsun inceltme. The per-item budget lives in player.item_refine_budget (016) and is read on
// the async DB connection; the callback re-validates the item and only then takes the costs.
namespace {
struct Range { int16_t min = 0, max = 0; };

bool ReadBudget(SQLMsg* msg, uint8_t& used)
{
	if (!msg || msg->uiSQLErrno || !msg->Get() || !msg->Get()->pSQLResult)
		return false;
	auto* result = msg->Get()->pSQLResult;
	if (mysql_num_fields(result) != 1 || mysql_num_rows(result) > 1)
		return false;
	used = 0;
	if (!mysql_num_rows(result))
		return true; // Only a successful empty SELECT means this item has not spent budget.
	MYSQL_ROW row = mysql_fetch_row(result);
	if (!row || !row[0] || !row[0][0])
		return false;
	unsigned value = 0;
	for (const char* p = row[0]; *p; ++p)
	{
		if (*p < '0' || *p > '9')
			return false;
		value = value * 10 + unsigned(*p - '0');
		if (value > AttrRefine::Budget)
			return false;
	}
	used = uint8_t(value);
	return true;
}

bool LineRange(LPITEM item, uint8_t line, Range& out)
{
	const int set = item->GetAttributeSetIndex();
	const BYTE type = item->GetAttributeType(line);
	if (set < 0 || !type)
		return false;
	auto it = g_map_itemAttr.find(type);
	if (it == g_map_itemAttr.end())
		return false;
	const TItemAttrTable& t = it->second;
	const int maxLevel = MINMAX(0, int(t.bMaxLevelBySet[set]), 5);
	if (!maxLevel)
		return false;
	out.min = int16_t(t.lValues[0]);
	out.max = int16_t(t.lValues[maxLevel - 1]);
	return out.max >= out.min && out.max > 0;
}

void Reply(LPCHARACTER ch, uint32_t sequence, uint8_t status, uint8_t line, LPITEM item, uint8_t used)
{
	if (!ch->GetDesc())
		return;
	AttrRefine::Result r{};
	r.sequence = sequence; r.status = status; r.line = line; r.used = used;
	r.dust = AttrRefine::DustCost(used); r.yang = AttrRefine::YangCost(used);
	Range range;
	if (item && line < AttrRefine::Lines && LineRange(item, line, range))
	{
		r.type = item->GetAttributeType(line); r.current = item->GetAttributeValue(line); r.min = range.min; r.max = range.max;
	}
	ch->GetDesc()->Packet(&r, sizeof(r));
}

LPITEM Target(LPCHARACTER ch, uint16_t cell)
{
	if (cell >= INVENTORY_MAX_NUM)
		return nullptr;
	LPITEM item = ch->GetInventoryItem(cell);
	if (!item || item->IsExchanging() || item->isLocked() || item->IsEquipped())
		return nullptr;
	return item;
}
}

void CHARACTER::AttrRefineRequest(const AttrRefine::Request& request)
{
	using namespace AttrRefine;
	if (!IsPC() || !GetDesc() || !Valid(request))
		return;
	if (request.sequence <= m_attrRefineSequence)
		return; // a replayed packet is never processed twice
	m_attrRefineSequence = request.sequence;
	if (m_attrRefinePending || IsDead() || !CanHandleItem() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() ||
		quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning())
	{
		Reply(this, request.sequence, Busy, request.line, nullptr, 0);
		return;
	}
	LPITEM item = Target(this, request.cell);
	Range range;
	if (!item)
	{
		Reply(this, request.sequence, Invalid, request.line, nullptr, 0);
		return;
	}
	if (!LineRange(item, request.line, range))
	{
		Reply(this, request.sequence, NoLine, request.line, item, 0);
		return;
	}
	m_attrRefinePending = true;
	const DWORD pid = GetPlayerID(), itemId = item->GetID();
	const DWORD handle = GetDesc()->GetHandle();
	const VID actor = GetVID();
	const BYTE type = item->GetAttributeType(request.line);
	const int16_t before = item->GetAttributeValue(request.line);
	const Request req = request;
	DBManager::instance().FuncQuery([pid, itemId, type, before, req, handle, actor](SQLMsg* msg) {
		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid);
		if (!ch || !ch->GetDesc() || ch->GetDesc()->GetHandle() != handle || ch->GetVID() != actor)
			return;
		ch->m_attrRefinePending = false;
		uint8_t used = 0;
		if (!ReadBudget(msg, used))
		{
			Reply(ch, req.sequence, DatabaseError, req.line, nullptr, 0);
			return;
		}
		// Re-validate: the item may have moved, been traded or changed while the query ran.
		LPITEM item = Target(ch, req.cell);
		Range range;
		if (!item || item->GetID() != itemId || item->GetAttributeType(req.line) != type || item->GetAttributeValue(req.line) != before ||
			!LineRange(item, req.line, range))
		{
			Reply(ch, req.sequence, Invalid, req.line, item && item->GetID() == itemId ? item : nullptr, used);
			return;
		}
		if (req.action == Preview)
		{
			Reply(ch, req.sequence, Ok, req.line, item, used);
			return;
		}
		if (used >= Budget) { Reply(ch, req.sequence, NoBudget, req.line, item, used); return; }
		if (ch->CountSpecifyItem(DustVnum) < DustCost(used)) { Reply(ch, req.sequence, NoDust, req.line, item, used); return; }
		if (ch->GetGold() < int64_t(YangCost(used))) { Reply(ch, req.sequence, NoYang, req.line, item, used); return; }
		if (ch->IsDead() || !ch->CanHandleItem() || ch->GetExchange() || ch->GetMyShop() || ch->IsOpenSafebox())
		{
			Reply(ch, req.sequence, Busy, req.line, item, used);
			return;
		}
		// Costs first, then the roll, then the budget row: all in this server tick.
		if (!ch->RemoveSpecifyItem(DustVnum, DustCost(used)))
		{
			Reply(ch, req.sequence, NoDust, req.line, item, used);
			return;
		}
		ch->PointChange(POINT_GOLD, -int(YangCost(used)), true);
		auto it = g_map_itemAttr.find(type);
		const int maxLevel = MINMAX(1, int(it->second.bMaxLevelBySet[item->GetAttributeSetIndex()]), 5);
		const int16_t rolled = int16_t(it->second.lValues[number(1, maxLevel) - 1]);
		const int16_t next = Apply(before, rolled);
		if (next != before)
			item->SetForceAttribute(req.line, type, next);
		DBManager::instance().Query("INSERT INTO player.item_refine_budget (item_id, used) VALUES (%u, 1) "
			"ON DUPLICATE KEY UPDATE used = LEAST(used + 1, %u)", itemId, unsigned(Budget));
		char hint[64];
		snprintf(hint, sizeof(hint), "line %u type %u %d->%d (rolled %d)", unsigned(req.line), unsigned(type), before, next, rolled);
		LogManager::instance().ItemLog(ch, item, "ATTR_REFINE", hint);
		Reply(ch, req.sequence, next != before ? Changed : Kept, req.line, item, uint8_t(used + 1));
	}, "SELECT used FROM player.item_refine_budget WHERE item_id = %u", itemId);
}
#endif
