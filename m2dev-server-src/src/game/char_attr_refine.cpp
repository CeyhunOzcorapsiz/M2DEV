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

uint8_t ReadBudget(SQLMsg* msg, uint8_t& used, bool& exists, std::string& observed)
{
	if (!msg || msg->uiSQLErrno || !msg->Get() || !msg->Get()->pSQLResult)
		return AttrRefine::DatabaseError;
	auto* result = msg->Get()->pSQLResult;
	if (mysql_num_fields(result) != 1 || mysql_num_rows(result) > 1)
		return AttrRefine::CorruptBudget;
	used = 0;
	exists = mysql_num_rows(result) != 0;
	if (!mysql_num_rows(result))
		return AttrRefine::Ok; // Only a successful empty SELECT means this item has not spent budget.
	MYSQL_ROW row = mysql_fetch_row(result);
	if (row && row[0])
		observed.assign(row[0], strnlen(row[0], 32));
	if (!row || !row[0] || !row[0][0])
		return AttrRefine::CorruptBudget;
	unsigned value = 0;
	for (const char* p = row[0]; *p; ++p)
	{
		if (*p < '0' || *p > '9')
			return AttrRefine::CorruptBudget;
		value = value * 10 + unsigned(*p - '0');
		if (value > AttrRefine::Budget)
			return AttrRefine::CorruptBudget;
	}
	used = uint8_t(value);
	return AttrRefine::Ok;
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

LPCHARACTER Actor(DWORD pid, DWORD handle, const VID& actor)
{
	LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid);
	return ch && ch->GetDesc() && ch->GetDesc()->GetPhase() == PHASE_GAME &&
		ch->GetDesc()->GetHandle() == handle && ch->GetVID() == actor ? ch : nullptr;
}

void BudgetError(const char* stage, DWORD itemId, uint8_t used, SQLMsg* msg)
{
	sys_err("ATTR_REFINE budget %s failed item=%u read_used=%u errno=%u affected=%u",
		stage, itemId, unsigned(used), msg ? msg->uiSQLErrno : 0,
		msg && msg->Get() ? msg->Get()->uiAffectedRows : 0);
}

void RefundBudget(DWORD itemId, uint8_t used, DWORD pid, DWORD handle, const VID& actor,
	const AttrRefine::Request& req, uint8_t status)
{
	// We own exactly one confirmed increment. Subtract it even if another session has
	// since incremented the same counter; comparing with used+1 would burn our credit.
	DBManager::instance().FuncQuery([itemId, used, pid, handle, actor, req, status](SQLMsg* msg) {
		const bool refunded = msg && !msg->uiSQLErrno && msg->Get() && msg->Get()->uiAffectedRows == 1;
		if (!refunded)
			BudgetError("refund (manual reconciliation required)", itemId, used, msg);
		if (LPCHARACTER ch = Actor(pid, handle, actor))
		{
			ch->m_attrRefinePending = false;
			Reply(ch, req.sequence, refunded ? status : AttrRefine::DatabaseError, req.line, nullptr, used);
		}
	}, "UPDATE player.item_refine_budget SET used=used-1 WHERE item_id=%u AND used>0 AND used<=%u",
		itemId, unsigned(AttrRefine::Budget));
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
		LPCHARACTER ch = Actor(pid, handle, actor);
		if (!ch)
			return;
		uint8_t used = 0;
		bool exists = false;
		std::string observed = "<unavailable>";
		const uint8_t readStatus = ReadBudget(msg, used, exists, observed);
		if (readStatus != Ok)
		{
			BudgetError("read", itemId, used, msg);
			sys_err("ATTR_REFINE budget read item=%u observed=%s status=%u", itemId, observed.c_str(), unsigned(readStatus));
			ch->m_attrRefinePending = false;
			Reply(ch, req.sequence, readStatus, req.line, nullptr, 0);
			return;
		}
		// No other request on this actor may start before reservation/refund completes.
		auto reject = [&](uint8_t status, LPITEM target) {
			ch->m_attrRefinePending = false;
			Reply(ch, req.sequence, status, req.line, target, used);
		};
		// Re-validate: the item may have moved, been traded or changed while the query ran.
		LPITEM item = Target(ch, req.cell);
		Range range;
		if (!item || item->GetID() != itemId || item->GetAttributeType(req.line) != type || item->GetAttributeValue(req.line) != before ||
			!LineRange(item, req.line, range))
		{
			reject(Invalid, item && item->GetID() == itemId ? item : nullptr);
			return;
		}
		if (req.action == Preview)
		{
			reject(Ok, item);
			return;
		}
		if (used >= Budget) { reject(NoBudget, item); return; }
		if (ch->CountSpecifyItem(DustVnum) < DustCost(used)) { reject(NoDust, item); return; }
		if (ch->GetGold() < int64_t(YangCost(used))) { reject(NoYang, item); return; }
		if (ch->IsDead() || !ch->CanHandleItem() || ch->GetExchange() || ch->GetMyShop() || ch->IsOpenSafebox())
		{
			reject(Busy, item);
			return;
		}
		auto approve = [pid, itemId, type, before, req, handle, actor, used](SQLMsg* written) {
			LPCHARACTER ch = Actor(pid, handle, actor);
			if (!written || written->uiSQLErrno || !written->Get() || written->Get()->uiAffectedRows != 1)
			{
				BudgetError("reserve", itemId, used, written);
				if (ch) { ch->m_attrRefinePending = false; Reply(ch, req.sequence, DatabaseError, req.line, nullptr, used); }
				return;
			}
			auto cancel = [&](uint8_t status) { RefundBudget(itemId, used, pid, handle, actor, req, status); };
			if (!ch) { cancel(Invalid); return; }
			LPITEM item = Target(ch, req.cell);
			Range range;
			if (!item || item->GetID() != itemId || item->GetAttributeType(req.line) != type ||
				item->GetAttributeValue(req.line) != before || !LineRange(item, req.line, range))
			{ cancel(Invalid); return; }
			if (ch->IsDead() || ch->IsStun() || !ch->CanHandleItem() || ch->GetExchange() || ch->GetMyShop() ||
				ch->GetShopOwner() || ch->IsOpenSafebox() || quest::CQuestManager::instance().GetPCForce(pid)->IsRunning())
			{ cancel(Busy); return; }
			if (ch->CountSpecifyItem(DustVnum) < DustCost(used)) { cancel(NoDust); return; }
			if (ch->GetGold() < int64_t(YangCost(used))) { cancel(NoYang); return; }
			// Only the confirmed DB winner pays and changes the item, in this callback's tick.
			if (!ch->RemoveSpecifyItem(DustVnum, DustCost(used))) { cancel(NoDust); return; }
			ch->PointChange(POINT_GOLD, -int(YangCost(used)), true);
			auto it = g_map_itemAttr.find(type);
			const int maxLevel = MINMAX(1, int(it->second.bMaxLevelBySet[item->GetAttributeSetIndex()]), 5);
			const int16_t rolled = int16_t(it->second.lValues[number(1, maxLevel) - 1]);
			const int16_t next = Apply(before, rolled);
			if (next != before) item->SetForceAttribute(req.line, type, next);
			ch->m_attrRefinePending = false;
			char hint[64];
			snprintf(hint, sizeof(hint), "line %u type %u %d->%d (rolled %d)", unsigned(req.line), unsigned(type), before, next, rolled);
			LogManager::instance().ItemLog(ch, item, "ATTR_REFINE", hint);
			Reply(ch, req.sequence, next != before ? Changed : Kept, req.line, item, uint8_t(used + 1));
		};
		if (exists)
			DBManager::instance().FuncQuery(approve,
				"UPDATE player.item_refine_budget SET used=used+1 WHERE item_id=%u AND used=%u", itemId, unsigned(used));
		else
			DBManager::instance().FuncQuery(approve,
				"INSERT INTO player.item_refine_budget (item_id,used) VALUES (%u,1)", itemId);
	}, "SELECT used FROM player.item_refine_budget WHERE item_id = %u", itemId);
}
#endif
