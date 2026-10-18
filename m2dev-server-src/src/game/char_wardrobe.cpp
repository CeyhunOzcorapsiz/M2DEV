#include "stdafx.h"
#ifdef ENABLE_WARDROBE
#include <vector>
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "db.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "buffer_manager.h"
#include "utils.h"
#include "common/wardrobe.h"
// D5.1 Gardırop. The look shown over an item never touches the item: only the visible part.
namespace {
const char* const LookFlag[Wardrobe::SlotCount] = {"wd.body", "wd.weapon"};
constexpr DWORD RequestCooldownMs = 500;

bool IsBodyArmor(const TItemTable* t) { return t && t->bType == ITEM_ARMOR && t->bSubType == ARMOR_BODY; }
bool IsCollectibleWeapon(const TItemTable* t) { return t && t->bType == ITEM_WEAPON && t->bSubType != WEAPON_ARROW; }

DWORD JobAntiFlag(BYTE job)
{
	switch (job)
	{
		case JOB_WARRIOR: return ITEM_ANTIFLAG_WARRIOR;
		case JOB_ASSASSIN: return ITEM_ANTIFLAG_ASSASSIN;
		case JOB_SURA: return ITEM_ANTIFLAG_SURA;
		case JOB_SHAMAN: return ITEM_ANTIFLAG_SHAMAN;
		default: return 0;
	}
}
}

bool CHARACTER::WardrobeFits(uint8_t slot, uint32_t look, uint32_t equipped) const
{
	const TItemTable* lookProto = ITEM_MANAGER::instance().GetTable(look);
	const TItemTable* itemProto = ITEM_MANAGER::instance().GetTable(equipped);
	if (!lookProto || !itemProto)
		return false;
	// The look must be one this character could wear itself (class and sex).
	const DWORD anti = lookProto->dwAntiFlags;
	if (anti & JobAntiFlag(GetJob()))
		return false;
	if ((anti & ITEM_ANTIFLAG_MALE) && GET_SEX(const_cast<CHARACTER*>(this)) == SEX_MALE)
		return false;
	if ((anti & ITEM_ANTIFLAG_FEMALE) && GET_SEX(const_cast<CHARACTER*>(this)) == SEX_FEMALE)
		return false;
	if (slot == Wardrobe::Body)
		return IsBodyArmor(lookProto) && IsBodyArmor(itemProto);
	// Weapons keep their own animation set, so only the same weapon kind can borrow a look.
	return IsCollectibleWeapon(lookProto) && IsCollectibleWeapon(itemProto) && lookProto->bSubType == itemProto->bSubType;
}

uint32_t CHARACTER::WardrobeLook(uint8_t slot, uint32_t equipped) const
{
	if (!IsPC() || slot >= Wardrobe::SlotCount || !m_wardrobeLoaded)
		return equipped;
	const int look = GetQuestFlag(LookFlag[slot]);
	if (look <= 0 || !m_wardrobe.count(static_cast<uint32_t>(look)) || !WardrobeFits(slot, static_cast<uint32_t>(look), equipped))
		return equipped;
	return static_cast<uint32_t>(look);
}

void CHARACTER::WardrobeRefreshParts()
{
	if (!IsPC())
		return;
	if (LPITEM weapon = GetWear(WEAR_WEAPON))
		if (weapon->GetType() == ITEM_WEAPON)
			SetPart(PART_WEAPON, static_cast<WORD>(WardrobeLook(Wardrobe::Weapon, weapon->GetVnum())));
	// A costume body overrides every armour look, as before.
	if (!GetWear(WEAR_COSTUME_BODY))
		if (LPITEM body = GetWear(WEAR_BODY))
			SetPart(PART_MAIN, static_cast<WORD>(WardrobeLook(Wardrobe::Body, body->GetVnum())));
	UpdatePacket();
}

void CHARACTER::WardrobeUnlock(uint32_t vnum)
{
	if (!IsPC() || !m_wardrobeLoaded || !GetDesc())
		return;
	const TItemTable* proto = ITEM_MANAGER::instance().GetTable(vnum);
	if (!IsBodyArmor(proto) && !IsCollectibleWeapon(proto))
		return;
	const uint32_t look = Wardrobe::LookOf(vnum);
	if (!ITEM_MANAGER::instance().GetTable(look) || m_wardrobe.count(look) || m_wardrobe.size() >= Wardrobe::MaxLooks)
		return;
	m_wardrobe.insert(look);
	DBManager::instance().Query("INSERT IGNORE INTO player.account_appearance (account_id, vnum, unlocked_at) VALUES (%u, %u, UNIX_TIMESTAMP())",
		GetDesc()->GetAccountTable().id, look);
	ChatPacket(CHAT_TYPE_INFO, "Gorunum Arsivi: yeni gorunum eklendi (%s).", ITEM_MANAGER::instance().GetTable(look)->szLocaleName);
}

void CHARACTER::LoadWardrobe()
{
	if (!IsPC() || !GetDesc())
		return;
	m_wardrobeLoaded = false;
	m_wardrobe.clear();
	const DWORD pid = GetPlayerID(), account = GetDesc()->GetAccountTable().id;
	DBManager::instance().FuncQuery([pid](SQLMsg* msg) {
		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(pid);
		if (!ch || !msg || !msg->Get())
			return;
		MYSQL_ROW row;
		while (msg->Get()->pSQLResult && (row = mysql_fetch_row(msg->Get()->pSQLResult)))
		{
			const uint32_t vnum = row[0] ? static_cast<uint32_t>(strtoul(row[0], nullptr, 10)) : 0;
			if (vnum && Wardrobe::LookOf(vnum) == vnum && ch->m_wardrobe.size() < Wardrobe::MaxLooks)
				ch->m_wardrobe.insert(vnum);
		}
		ch->m_wardrobeLoaded = true;
		// Items worn since before this feature existed join the collection now.
		if (LPITEM weapon = ch->GetWear(WEAR_WEAPON))
			ch->WardrobeUnlock(weapon->GetVnum());
		if (LPITEM body = ch->GetWear(WEAR_BODY))
			ch->WardrobeUnlock(body->GetVnum());
		ch->WardrobeRefreshParts();
	}, "SELECT vnum FROM player.account_appearance WHERE account_id = %u ORDER BY vnum LIMIT %u", account, unsigned(Wardrobe::MaxLooks));
}

void CHARACTER::WardrobeSend(uint32_t sequence, uint8_t action, uint8_t status)
{
	if (!GetDesc())
		return;
	std::vector<uint32_t> looks(m_wardrobe.begin(), m_wardrobe.end());
	Wardrobe::Head head{};
	head.sequence = sequence;
	head.action = action;
	head.status = status;
	for (uint8_t s = 0; s < Wardrobe::SlotCount; ++s)
		head.looks[s] = static_cast<uint32_t>(MAX(0, GetQuestFlag(LookFlag[s])));
	head.count = static_cast<uint16_t>(MIN(looks.size(), static_cast<size_t>(Wardrobe::MaxLooks)));
	head.length = static_cast<uint16_t>(sizeof(head) + head.count * sizeof(uint32_t));
	TEMP_BUFFER buf(head.length);
	buf.write(&head, sizeof(head));
	if (head.count)
		buf.write(looks.data(), static_cast<int>(head.count * sizeof(uint32_t)));
	GetDesc()->Packet(buf.read_peek(), buf.size());
}

void CHARACTER::WardrobeRequest(const Wardrobe::Request& request)
{
	if (!IsPC() || !GetDesc() || !Wardrobe::Valid(request))
		return;
	const DWORD now = get_dword_time();
	if (request.action != Wardrobe::List && now - m_wardrobeRequestAt < RequestCooldownMs)
	{
		WardrobeSend(request.sequence, request.action, Wardrobe::Busy);
		return;
	}
	m_wardrobeRequestAt = now;
	if (!m_wardrobeLoaded)
	{
		WardrobeSend(request.sequence, request.action, Wardrobe::NotLoaded);
		return;
	}
	uint8_t status = Wardrobe::Ok;
	if (request.action == Wardrobe::Apply || request.action == Wardrobe::Clear)
	{
		LPITEM item = GetWear(request.slot == Wardrobe::Body ? WEAR_BODY : WEAR_WEAPON);
		if (request.action == Wardrobe::Clear)
			SetQuestFlag(LookFlag[request.slot], 0);
		else if (!m_wardrobe.count(request.vnum))
			status = Wardrobe::NotCollected;
		else if (!item)
			status = Wardrobe::NothingEquipped;
		else if (!WardrobeFits(request.slot, request.vnum, item->GetVnum()))
			status = Wardrobe::Incompatible;
		else if (GetGold() < Wardrobe::ApplyFee)
			status = Wardrobe::NoYang;
		else
		{
			PointChange(POINT_GOLD, -static_cast<int>(Wardrobe::ApplyFee), true);
			SetQuestFlag(LookFlag[request.slot], static_cast<int>(request.vnum));
			LogManager::instance().CharLog(this, request.vnum, "WARDROBE_APPLY", request.slot == Wardrobe::Body ? "body" : "weapon");
		}
		if (status == Wardrobe::Ok)
			WardrobeRefreshParts();
	}
	WardrobeSend(request.sequence, request.action, status);
}
#endif
