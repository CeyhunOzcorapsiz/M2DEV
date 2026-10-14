#include "stdafx.h"
#ifdef ENABLE_CONTRACTS
#include "char.h"
#include "desc.h"
#include "item.h"
#include "log.h"
#include "party.h"
#include "questmanager.h"
#include "utils.h"
#include "common/contracts.h"
// Rota Sözleşmeleri (Revizyon 08). State is kept in quest flags, which travel with the
// character save (relog and channel change keep it); offers are recomputed, never stored.
namespace {
const char* const FKind = "contract.kind";
const char* const FFamily = "contract.family";
const char* const FSlot = "contract.slot";
const char* const FTarget = "contract.target";
const char* const FProgress = "contract.progress";
const char* const FExpire = "contract.expire";
const char* const FReward = "contract.reward";
const char* const FCount = "contract.count";
const char* const FDay = "contract.day";
const char* const FDone = "contract.done";

uint32_t Now() { return uint32_t(get_global_time()); }

void SendInfo(LPCHARACTER ch, uint32_t sequence, uint8_t status, uint8_t family, uint8_t slot, const Contract::Offer& o,
	uint16_t progress, uint32_t remaining, bool done)
{
	if (!ch->GetDesc())
		return;
	Contract::Info info{};
	info.sequence = sequence; info.status = status; info.family = family; info.slot = slot; info.kind = o.kind;
	info.target = o.target; info.progress = progress; info.rewardVnum = o.rewardVnum; info.rewardCount = o.rewardCount;
	info.remainingSec = remaining; info.done = done ? 1 : 0;
	ch->GetDesc()->Packet(&info, sizeof(info));
}
}

uint16_t CHARACTER::ContractDoneMask()
{
	// The done mask belongs to one UTC day; a new day clears it.
	const int today = int(Contract::DayOf(Now()));
	if (GetQuestFlag(FDay) != today)
	{
		SetQuestFlag(FDay, today);
		SetQuestFlag(FDone, 0);
	}
	return uint16_t(GetQuestFlag(FDone));
}

void CHARACTER::SendActiveContract(uint32_t sequence, uint8_t status)
{
	Contract::Offer o;
	o.kind = uint8_t(GetQuestFlag(FKind));
	if (!o.kind)
	{
		SendInfo(this, sequence, status, 0, Contract::ActiveSlot, o, 0, 0, false);
		return;
	}
	o.target = uint16_t(GetQuestFlag(FTarget));
	o.rewardVnum = uint32_t(GetQuestFlag(FReward));
	o.rewardCount = uint8_t(GetQuestFlag(FCount));
	const uint32_t expire = uint32_t(GetQuestFlag(FExpire)), now = Now();
	SendInfo(this, sequence, status, uint8_t(GetQuestFlag(FFamily)), Contract::ActiveSlot, o,
		uint16_t(GetQuestFlag(FProgress)), expire > now ? expire - now : 0, false);
}

void CHARACTER::ContractRequest(const Contract::Request& request)
{
	using namespace Contract;
	if (!IsPC() || !GetDesc() || !Valid(request))
		return;
	if (request.sequence <= m_contractSequence)
		return; // a replayed packet never accepts or pays twice
	m_contractSequence = request.sequence;
	if (IsDead() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner())
	{
		SendActiveContract(request.sequence, Busy);
		return;
	}
	const uint16_t done = ContractDoneMask();
	const uint32_t day = DayOf(Now());
	switch (request.action)
	{
		case List:
			for (uint8_t slot = 0; slot < SlotCount; ++slot)
				SendInfo(this, request.sequence, Ok, request.family, slot,
					MakeOffer(GetPlayerID(), day, request.family, slot, GetJob(), GetSkillGroup()), 0, DurationSec,
					(done & DoneBit(request.family, slot)) != 0);
			SendActiveContract(request.sequence, Ok);
			return;
		case Accept:
		{
			if (GetQuestFlag(FKind)) { SendActiveContract(request.sequence, HasActive); return; }
			if (done & DoneBit(request.family, request.slot)) { SendActiveContract(request.sequence, Done); return; }
			const Offer o = MakeOffer(GetPlayerID(), day, request.family, request.slot, GetJob(), GetSkillGroup());
			if (!o.kind || !o.target) { SendActiveContract(request.sequence, Invalid); return; }
			SetQuestFlag(FDone, done | DoneBit(request.family, request.slot)); // an offer is taken once a day
			SetQuestFlag(FFamily, request.family);
			SetQuestFlag(FSlot, request.slot);
			SetQuestFlag(FTarget, o.target);
			SetQuestFlag(FProgress, 0);
			SetQuestFlag(FReward, int(o.rewardVnum));
			SetQuestFlag(FCount, o.rewardCount);
			SetQuestFlag(FExpire, int(Now() + DurationSec));
			SetQuestFlag(FKind, o.kind); // written last: the contract is live only once complete
			LogManager::instance().CharLog(this, o.kind, "CONTRACT_ACCEPT", "");
			SendActiveContract(request.sequence, Ok);
			return;
		}
		case Claim:
		{
			if (!GetQuestFlag(FKind)) { SendActiveContract(request.sequence, NoActive); return; }
			if (GetQuestFlag(FProgress) < GetQuestFlag(FTarget)) { SendActiveContract(request.sequence, NotFinished); return; }
			const uint32_t vnum = uint32_t(GetQuestFlag(FReward));
			const int count = MINMAX(1, GetQuestFlag(FCount), 200);
			// Clear first, then pay: a second Claim in the same tick finds no active contract.
			SetQuestFlag(FKind, 0);
			SetQuestFlag(FProgress, 0);
#ifdef ENABLE_MAILBOX
			GiveItemOrMail(vnum, BYTE(count), Mailbox::System);
#else
			AutoGiveItem(vnum, BYTE(count));
#endif
			char hint[32];
			snprintf(hint, sizeof(hint), "%u x%d", vnum, count);
			LogManager::instance().CharLog(this, vnum, "CONTRACT_CLAIM", hint);
#ifdef ENABLE_ACHIEVEMENTS
			AchievementNote(Achievement::Contracts, 1);
#endif
			SendActiveContract(request.sequence, Ok);
			return;
		}
		case Abandon:
			if (!GetQuestFlag(FKind)) { SendActiveContract(request.sequence, NoActive); return; }
			SetQuestFlag(FKind, 0);
			SetQuestFlag(FProgress, 0);
			LogManager::instance().CharLog(this, 0, "CONTRACT_ABANDON", "");
			SendActiveContract(request.sequence, Ok);
			return;
	}
}

void CHARACTER::ContractProgress(uint8_t kind, uint16_t amount)
{
	if (!IsPC() || !amount)
		return;
	const int active = GetQuestFlag(FKind);
	if (active != kind)
		return;
	const uint32_t expire = uint32_t(GetQuestFlag(FExpire));
	if (Now() >= expire)
		return; // expired contracts stop counting; the player can abandon them
	const int target = GetQuestFlag(FTarget), progress = GetQuestFlag(FProgress);
	if (progress >= target)
		return;
	SetQuestFlag(FProgress, MIN(target, progress + amount));
	SendActiveContract(0, Contract::Ok);
}

void CHARACTER::ContractOnKill(LPCHARACTER victim)
{
	if (!victim || victim->IsPC())
		return;
	// The killer and party members on the same map near the kill share contract progress.
	struct Credit
	{
		LPCHARACTER victim;
		void operator()(LPCHARACTER m)
		{
			if (!m || m->IsDead() || m->GetMapIndex() != victim->GetMapIndex() ||
				DISTANCE_APPROX(m->GetX() - victim->GetX(), m->GetY() - victim->GetY()) > 5000)
				return;
			if (victim->IsStone())
				m->ContractProgress(Contract::KillStones, 1);
			else if (victim->IsMonster())
			{
				if (victim->GetMobRank() >= MOB_RANK_BOSS)
					m->ContractProgress(Contract::KillBosses, 1);
				if (victim->GetLevel() + 15 >= m->GetLevel())
					m->ContractProgress(Contract::KillMobs, 1);
				if (abs(int(victim->GetLevel()) - int(m->GetLevel())) <= 5)
					m->ContractProgress(Contract::KillNearLevel, 1);
			}
		}
	} credit{victim};
	if (GetParty())
		GetParty()->ForEachOnlineMember(credit);
	else
		credit(this);
}
#endif
