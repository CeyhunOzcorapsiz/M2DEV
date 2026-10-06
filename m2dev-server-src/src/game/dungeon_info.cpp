#include "stdafx.h"

#ifdef ENABLE_DUNGEON_INFO

#include "dungeon_info.h"
#include "char.h"
#include "item.h"
#include "utils.h"
#include "desc.h"
#include "map_location.h"
#include <limits>

CDungeonInfoManager::CDungeonInfoManager()
{
	Initialize();
}

CDungeonInfoManager::~CDungeonInfoManager()
{
	m_vecDungeons.clear();
}

void CDungeonInfoManager::Initialize()
{
	m_vecDungeons.clear();

	// 1. Seytan Kulesi (Demon Tower)
	{
		TDungeonData d;
		d.bIndex = 1;
		d.strName = "Seytan Kulesi (Azrail)";
		d.wMinLevel = 40;
		d.wMaxLevel = 300;
		d.bPartyType = 0; // Solo/Grup
		d.dwTicketVnum = 0; // Ucretsiz
		d.wTicketCount = 0;
		d.dwCooldownSec = 0;
		d.lWarpX = 590500;
		d.lWarpY = 110500;
		d.dwBossVnum = 1093; // Lusifer / Azrail
		d.strFlagName = "dungeon_cd.tower";
		m_vecDungeons.push_back(d);
	}

	// 2. Seytan Katakombu (Devil's Catacomb)
	{
		TDungeonData d;
		d.bIndex = 2;
		d.strName = "Seytan Katakombu (Dr. House)";
		d.wMinLevel = 75;
		d.wMaxLevel = 300;
		d.bPartyType = 0;
		d.dwTicketVnum = 30319; // Kuculen Kafa
		d.wTicketCount = 1;
		d.dwCooldownSec = 1800; // 30 min
		d.lWarpX = 591500;
		d.lWarpY = 100500;
		d.dwBossVnum = 2598; // Azrail / Dr. House
		d.strFlagName = "dungeon_cd.catacomb";
		m_vecDungeons.push_back(d);
	}

	// 3. Beran-Setaou (Mavi Ejderha)
	{
		TDungeonData d;
		d.bIndex = 3;
		d.strName = "Beran-Setaou (Mavi Ejderha)";
		d.wMinLevel = 75;
		d.wMaxLevel = 300;
		d.bPartyType = 2; // Grup
		d.dwTicketVnum = 30179; // Kivrik Anahtar
		d.wTicketCount = 3;
		d.dwCooldownSec = 3600; // 1 hour
		d.lWarpX = 843600;
		d.lWarpY = 1066900;
		d.dwBossVnum = 2493; // Beran-Setaou
		d.strFlagName = "dungeon_cd.dragon";
		m_vecDungeons.push_back(d);
	}

	// 4. Razador (Kirmizi Ejderha Kalesi)
	{
		TDungeonData d;
		d.bIndex = 4;
		d.strName = "Razador (Kirmizi Ejderha)";
		d.wMinLevel = 100;
		d.wMaxLevel = 300;
		d.bPartyType = 0;
		d.dwTicketVnum = 71095; // Gecit Bileti
		d.wTicketCount = 1;
		d.dwCooldownSec = 3600;
		d.lWarpX = 614200;
		d.lWarpY = 706800;
		d.dwBossVnum = 6091; // Razador
		d.strFlagName = "dungeon_cd.razador";
		m_vecDungeons.push_back(d);
	}

	// 5. Nemere (Gozetleme Kulesi)
	{
		TDungeonData d;
		d.bIndex = 5;
		d.strName = "Nemere (Gozetleme Kulesi)";
		d.wMinLevel = 100;
		d.wMaxLevel = 300;
		d.bPartyType = 0;
		d.dwTicketVnum = 71095; // Gecit Bileti
		d.wTicketCount = 1;
		d.dwCooldownSec = 3600;
		d.lWarpX = 432000;
		d.lWarpY = 165000;
		d.dwBossVnum = 6191; // Nemere
		d.strFlagName = "dungeon_cd.nemere";
		m_vecDungeons.push_back(d);
	}

	// 6. Zodyak Tapinagi (Zodiac Temple)
	{
		TDungeonData d;
		d.bIndex = 6;
		d.strName = "Zodyak Tapinagi";
		d.wMinLevel = 105;
		d.wMaxLevel = 300;
		d.bPartyType = 0;
		d.dwTicketVnum = 33026; // Zodyak Prizmasi
		d.wTicketCount = 2;
		d.dwCooldownSec = 7200; // 2 hours
		d.lWarpX = 334600;
		d.lWarpY = 1378100;
		d.dwBossVnum = 2750; // Zodyak Boss
		d.strFlagName = "dungeon_cd.zodiac";
		m_vecDungeons.push_back(d);
	}

	// 7. Meley Ini (Meley's Lair)
	{
		TDungeonData d;
		d.bIndex = 7;
		d.strName = "Meley Ini (Ejderha Siginagi)";
		d.wMinLevel = 105;
		d.wMaxLevel = 300;
		d.bPartyType = 2; // Grup
		d.dwTicketVnum = 71095;
		d.wTicketCount = 2;
		d.dwCooldownSec = 7200;
		d.lWarpX = 600000;
		d.lWarpY = 687000;
		d.dwBossVnum = 6193; // Meley
		d.strFlagName = "dungeon_cd.meley";
		m_vecDungeons.push_back(d);
	}

	// 8. Hidra Gemi Savunmasi (Hydra Ship Defense)
	{
		TDungeonData d;
		d.bIndex = 8;
		d.strName = "Hidra Gemi Savunmasi";
		d.wMinLevel = 110;
		d.wMaxLevel = 300;
		d.bPartyType = 0;
		d.dwTicketVnum = 71095;
		d.wTicketCount = 2;
		d.dwCooldownSec = 5400; // 90 min
		d.lWarpX = 896500;
		d.lWarpY = 24500;
		d.dwBossVnum = 3964; // Buyuk Hidra
		d.strFlagName = "dungeon_cd.hydra";
		m_vecDungeons.push_back(d);
	}

	// 9. Jotun Thrym (Buyulu Orman)
	{
		TDungeonData d;
		d.bIndex = 9;
		d.strName = "Jotun Thrym (Buyulu Orman)";
		d.wMinLevel = 115;
		d.wMaxLevel = 300;
		d.bPartyType = 0;
		d.dwTicketVnum = 30613; // Orman Kristali
		d.wTicketCount = 1;
		d.dwCooldownSec = 7200;
		d.lWarpX = 816500;
		d.lWarpY = 1505000;
		d.dwBossVnum = 6407; // Jotun Thrym
		d.strFlagName = "dungeon_cd.jotun";
		m_vecDungeons.push_back(d);
	}

	// 10. Kristal Zindan (Celestial World 2.0)
	{
		TDungeonData d;
		d.bIndex = 10;
		d.strName = "Kristal Zindan (Celestial 2.0)";
		d.wMinLevel = 130;
		d.wMaxLevel = 300;
		d.bPartyType = 0;
		d.dwTicketVnum = 71095;
		d.wTicketCount = 3;
		d.dwCooldownSec = 7200;
		d.lWarpX = 1049600;
		d.lWarpY = 1049600;
		d.dwBossVnum = 2495; // Gokyuzu Ejderhasi
		d.strFlagName = "dungeon_cd.crystal";
		m_vecDungeons.push_back(d);
	}
}

const TDungeonData* CDungeonInfoManager::GetDungeon(BYTE bIndex) const
{
	for (const auto& d : m_vecDungeons)
	{
		if (d.bIndex == bIndex)
			return &d;
	}
	return nullptr;
}

void CDungeonInfoManager::SendDungeonList(LPCHARACTER ch)
{
	if (!ch)
		return;

	int now = (int)get_global_time();

	for (const auto& d : m_vecDungeons)
	{
		int cd = ch->GetQuestFlag(d.strFlagName);
		int remainCd = 0;
		if (cd > now)
			remainCd = cd - now;

		int isAvailable = 1;
		if (ch->GetLevel() < d.wMinLevel || ch->GetLevel() > d.wMaxLevel)
			isAvailable = 0;
		else if (remainCd > 0)
			isAvailable = 2; // Cooling down

		// Send packet command: DungeonInfo index minLv maxLv partyType ticketVnum ticketCount remainCd bossVnum isAvailable
		ch->ChatPacket(CHAT_TYPE_COMMAND, "DungeonInfo %d %d %d %d %u %d %d %u %d",
			d.bIndex,
			d.wMinLevel,
			d.wMaxLevel,
			d.bPartyType,
			d.dwTicketVnum,
			d.wTicketCount,
			remainCd,
			d.dwBossVnum,
			isAvailable);
	}
}

DungeonJournal::Row CDungeonInfoManager::BuildJournalRow(LPCHARACTER ch, const TDungeonData& d) const
{
    DungeonJournal::Row row{};
    row.index = d.bIndex;
    row.minimum = d.wMinLevel;
    row.maximum = d.wMaxLevel;
    row.partyType = d.bPartyType;
    row.ticket = d.dwTicketVnum;
    row.ticketCount = d.wTicketCount;
    row.cooldown = d.dwCooldownSec;
    row.boss = d.dwBossVnum;
    strlcpy(row.name, d.strName.c_str(), sizeof(row.name));
    const int64_t expiry = ch->GetQuestFlag(d.strFlagName);
    const int64_t now = get_global_time();
    row.remaining = expiry > now ? static_cast<uint32_t>(expiry - now) : 0;
    const auto& warp = ch->GetWarpPosition();
    const bool busy = ch->IsDead() || ch->IsStun() || ch->IsObserverMode() || !ch->CanWarp() || warp.x || warp.y;
    const bool ticket = !d.dwTicketVnum || ch->CountSpecifyItem(d.dwTicketVnum) >= d.wTicketCount;
    row.state = DungeonJournal::Evaluate(ch->GetLevel(), row.minimum, row.maximum,
        row.partyType, ch->GetParty() != nullptr, ticket, row.remaining, busy);
    if (row.state == DungeonJournal::Ready)
    {
        uint32_t address = 0;
        int32_t map = 0;
        uint16_t port = 0;
        if (!CMapLocation::instance().Get(d.lWarpX, d.lWarpY, map, address, port))
            row.state = DungeonJournal::MapUnavailable;
    }
    return row;
}

void CDungeonInfoManager::HandleJournal(LPCHARACTER ch, const DungeonJournal::CGRequest& request)
{
    if (!ch || !ch->IsPC() || !ch->GetDesc() || !DungeonJournal::Valid(request)) return;
    DungeonJournal::GCResult result{};
    result.header = DungeonJournal::GCHeader;
    result.length = sizeof(result);
    result.operation = request.operation;
    result.sequence = request.sequence;
    const uint32_t now = get_dword_time();
    const auto operation = request.operation;
    if (ch->m_dungeonJournalSequence[operation] && uint32_t(now - ch->m_dungeonJournalTime[operation]) < 500)
        result.status = DungeonJournal::RateLimited;
    else
    {
        ch->m_dungeonJournalSequence[operation] = request.sequence;
        ch->m_dungeonJournalTime[operation] = now;
        if (request.operation == DungeonJournal::Travel)
            result.status = WarpToDungeon(ch, request.index);
        else
            for (const auto& dungeon : m_vecDungeons)
            {
                if (result.count == DungeonJournal::MaxRows) break;
                result.rows[result.count++] = BuildJournalRow(ch, dungeon);
            }
    }
    ch->GetDesc()->Packet(&result, sizeof(result));
}

uint8_t CDungeonInfoManager::WarpToDungeon(LPCHARACTER ch, BYTE index)
{
    if (!ch || !ch->IsPC() || !ch->GetDesc()) return DungeonJournal::Busy;
    const auto* dungeon = GetDungeon(index);
    if (!dungeon) return DungeonJournal::InvalidRequest;
    const auto row = BuildJournalRow(ch, *dungeon);
    if (row.state != DungeonJournal::Ready) return row.state;
    const int64_t now = get_global_time();
    if (now < 0 || now + dungeon->dwCooldownSec > std::numeric_limits<int>::max())
        return DungeonJournal::MapUnavailable; // Quest flags store signed 32-bit timestamps.
    uint32_t address = 0;
    int32_t map = 0;
    uint16_t port = 0;
    if (!CMapLocation::instance().Get(dungeon->lWarpX, dungeon->lWarpY, map, address, port))
        return DungeonJournal::MapUnavailable;
    // Failure must not consume a ticket or start a cooldown. No async gap between checks and warp.
    if (!ch->WarpSet(dungeon->lWarpX, dungeon->lWarpY)) return DungeonJournal::MapUnavailable;
    if (dungeon->dwTicketVnum) ch->RemoveSpecifyItem(dungeon->dwTicketVnum, dungeon->wTicketCount);
    if (dungeon->dwCooldownSec) ch->SetQuestFlag(dungeon->strFlagName, static_cast<int>(now + dungeon->dwCooldownSec));
    return DungeonJournal::Ready;
}

#endif
