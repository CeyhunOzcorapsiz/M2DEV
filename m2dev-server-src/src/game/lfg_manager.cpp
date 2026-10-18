#include "stdafx.h"
#ifdef ENABLE_LFG
#include <algorithm>
#include "lfg_manager.h"
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "party.h"
#include "buffer_manager.h"
#include "utils.h"

namespace
{
	uint8_t MemberCount(LPCHARACTER ch)
	{
		return ch->GetParty() ? static_cast<uint8_t>(MIN(ch->GetParty()->GetMemberCount(), 255u)) : 1;
	}
}

void CLfgManager::Prune()
{
	const time_t now = get_global_time();
	m_listings.erase(std::remove_if(m_listings.begin(), m_listings.end(), [now](const Listing& l) {
		LPCHARACTER leader = CHARACTER_MANAGER::instance().FindByPID(l.leaderPid);
		// Gone when it expires, the leader left this core, or the party is no longer theirs / is full.
		return now >= l.expiresAt || !leader
			|| (leader->GetParty() && leader->GetParty()->GetLeaderPID() != l.leaderPid)
			|| MemberCount(leader) >= Lfg::PartyMax;
	}), m_listings.end());
	if (m_lastRequest.size() > 20000)
		m_lastRequest.clear();
}

CLfgManager::Listing* CLfgManager::Find(uint32_t id)
{
	for (auto& l : m_listings)
		if (l.id == id)
			return &l;
	return nullptr;
}

CLfgManager::Listing* CLfgManager::FindByLeader(DWORD pid)
{
	for (auto& l : m_listings)
		if (l.leaderPid == pid)
			return &l;
	return nullptr;
}

uint8_t CLfgManager::Create(LPCHARACTER ch, const Lfg::Request& request)
{
	if (ch->GetParty() && ch->GetParty()->GetLeaderPID() != ch->GetPlayerID())
		return Lfg::NotLeader;
	if (MemberCount(ch) >= Lfg::PartyMax)
		return Lfg::Full;
	Listing* existing = FindByLeader(ch->GetPlayerID());
	if (!existing && m_listings.size() >= Lfg::MaxListings)
		return Lfg::ListingsFull;
	Listing listing;
	if (existing)
		listing = *existing;          // editing keeps the id and the applicants
	else
	{
		if (m_nextId == 0)
			m_nextId = 1;
		listing.id = m_nextId++;
	}
	listing.leaderPid = ch->GetPlayerID();
	listing.goal = request.goal;
	listing.classes = request.classes;
	listing.minLevel = request.minLevel;
	memcpy(listing.note, request.note, sizeof(listing.note));
	listing.note[Lfg::NoteLen - 1] = 0;
	listing.expiresAt = get_global_time() + Lfg::ListingSeconds;
	if (existing)
		*existing = listing;
	else
		m_listings.push_back(listing);
	return Lfg::Ok;
}

uint8_t CLfgManager::Apply(LPCHARACTER ch, uint32_t id)
{
	Listing* l = Find(id);
	if (!l)
		return Lfg::NotFound;
	if (l->leaderPid == ch->GetPlayerID())
		return Lfg::Invalid;
	if (ch->GetParty())
		return Lfg::InParty;
	if (ch->GetLevel() < l->minLevel)
		return Lfg::LevelTooLow;
	if (!Lfg::JobAllowed(l->classes, ch->GetJob()))
		return Lfg::WrongClass;
	if (std::find(l->applicants.begin(), l->applicants.end(), ch->GetPlayerID()) != l->applicants.end())
		return Lfg::AlreadyApplied;
	if (l->applicants.size() >= Lfg::MaxApplicants)
		return Lfg::TooManyApplicants;
	l->applicants.push_back(ch->GetPlayerID());
	if (LPCHARACTER leader = CHARACTER_MANAGER::instance().FindByPID(l->leaderPid))
		leader->ChatPacket(CHAT_TYPE_INFO, "[Grup Bulucu] %s (Sv. %d) ilanina basvurdu. Grup Bulucu > Ilanim'dan kabul edebilirsin.", ch->GetName(), ch->GetLevel());
	return Lfg::Ok;
}

uint8_t CLfgManager::Answer(LPCHARACTER leader, DWORD applicant, bool accept)
{
	Listing* l = FindByLeader(leader->GetPlayerID());
	if (!l)
		return Lfg::NotFound;
	auto it = std::find(l->applicants.begin(), l->applicants.end(), applicant);
	if (it == l->applicants.end())
		return Lfg::NotFound;
	l->applicants.erase(it);
	if (!accept)
		return Lfg::Ok;
	LPCHARACTER target = CHARACTER_MANAGER::instance().FindByPID(applicant);
	if (!target || !target->GetDesc())
		return Lfg::NotFound;
	// The normal invite: the applicant still confirms it and every party rule is checked again.
	leader->PartyInvite(target);
	return Lfg::Ok;
}

void CLfgManager::Handle(LPCHARACTER ch, const Lfg::Request& request)
{
	if (!ch || !ch->IsPC() || !ch->GetDesc() || !Lfg::Valid(request))
		return;
	const DWORD now = get_dword_time();
	auto last = m_lastRequest.find(ch->GetPlayerID());
	if (last != m_lastRequest.end() && now - last->second < Lfg::RequestCooldownMs && request.action != Lfg::List)
	{
		Send(ch, request.sequence, request.action, Lfg::Busy);
		return;
	}
	m_lastRequest[ch->GetPlayerID()] = now;
	Prune();

	uint8_t status = Lfg::Ok;
	switch (request.action)
	{
		case Lfg::Create: status = Create(ch, request); break;
		case Lfg::Remove:
		{
			const DWORD pid = ch->GetPlayerID();
			m_listings.erase(std::remove_if(m_listings.begin(), m_listings.end(),
				[pid](const Listing& l) { return l.leaderPid == pid; }), m_listings.end());
			break;
		}
		case Lfg::Apply: status = Apply(ch, request.listing); break;
		case Lfg::Accept: status = Answer(ch, request.applicant, true); break;
		case Lfg::Decline: status = Answer(ch, request.applicant, false); break;
		default: break;
	}
	Send(ch, request.sequence, request.action, status);
}

void CLfgManager::Send(LPCHARACTER ch, uint32_t sequence, uint8_t action, uint8_t status)
{
	const time_t now = get_global_time();
	std::vector<Lfg::Entry> entries;
	std::vector<Lfg::Applicant> applicants;
	for (const auto& l : m_listings)
	{
		LPCHARACTER leader = CHARACTER_MANAGER::instance().FindByPID(l.leaderPid);
		if (!leader || entries.size() >= Lfg::MaxListings)
			continue;
		Lfg::Entry e{};
		e.id = l.id;
		e.leaderPid = l.leaderPid;
		strlcpy(e.leaderName, leader->GetName(), sizeof(e.leaderName));
		e.leaderLevel = static_cast<uint16_t>(leader->GetLevel());
		e.minLevel = l.minLevel;
		e.goal = l.goal;
		e.classes = l.classes;
		e.members = MemberCount(leader);
		e.applied = std::find(l.applicants.begin(), l.applicants.end(), ch->GetPlayerID()) != l.applicants.end();
		e.mine = l.leaderPid == ch->GetPlayerID();
		e.minutesLeft = static_cast<uint16_t>(l.expiresAt > now ? (l.expiresAt - now + 59) / 60 : 0);
		memcpy(e.note, l.note, sizeof(e.note));
		entries.push_back(e);
		if (e.mine)
			for (DWORD pid : l.applicants)
				if (LPCHARACTER a = CHARACTER_MANAGER::instance().FindByPID(pid))
				{
					Lfg::Applicant row{};
					row.pid = pid;
					strlcpy(row.name, a->GetName(), sizeof(row.name));
					row.level = static_cast<uint16_t>(a->GetLevel());
					row.job = a->GetJob();
					applicants.push_back(row);
				}
	}
	Lfg::Head head{};
	head.sequence = sequence;
	head.action = action;
	head.status = status;
	head.count = static_cast<uint8_t>(entries.size());
	head.applicants = static_cast<uint8_t>(MIN(applicants.size(), static_cast<size_t>(Lfg::MaxApplicants)));
	head.length = static_cast<uint16_t>(sizeof(head) + entries.size() * sizeof(Lfg::Entry) + head.applicants * sizeof(Lfg::Applicant));
	TEMP_BUFFER buf(head.length);
	buf.write(&head, sizeof(head));
	if (!entries.empty())
		buf.write(entries.data(), static_cast<int>(entries.size() * sizeof(Lfg::Entry)));
	if (head.applicants)
		buf.write(applicants.data(), static_cast<int>(head.applicants * sizeof(Lfg::Applicant)));
	ch->GetDesc()->Packet(buf.read_peek(), buf.size());
}
#endif
