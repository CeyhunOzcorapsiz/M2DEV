#pragma once

#ifdef ENABLE_DUNGEON_INFO

#include <vector>
#include <string>
#include "char.h"
#include "singleton.h"
#include "common/dungeon_journal.h"

struct TDungeonData
{
	BYTE bIndex;
	std::string strName;
	WORD wMinLevel;
	WORD wMaxLevel;
	BYTE bPartyType;        // 0: Solo/Party, 1: Solo only, 2: Party only
	DWORD dwTicketVnum;     // Ticket item vnum (0 if none)
	WORD wTicketCount;      // Number of tickets needed
	DWORD dwCooldownSec;    // Cooldown duration
	long lWarpX;            // Teleport X
	long lWarpY;            // Teleport Y
	DWORD dwBossVnum;       // Boss mob Vnum
	std::string strFlagName;// Cooldown quest flag
};

class CDungeonInfoManager : public singleton<CDungeonInfoManager>
{
public:
	CDungeonInfoManager();
	virtual ~CDungeonInfoManager();

	void Initialize();
	const TDungeonData* GetDungeon(BYTE bIndex) const;
	const std::vector<TDungeonData>& GetDungeons() const { return m_vecDungeons; }

	void SendDungeonList(LPCHARACTER ch);
	uint8_t WarpToDungeon(LPCHARACTER ch, BYTE bDungeonIndex);
	void HandleJournal(LPCHARACTER ch, const DungeonJournal::CGRequest& request);
	DungeonJournal::Row BuildJournalRow(LPCHARACTER ch, const TDungeonData& dungeon) const;

private:
	std::vector<TDungeonData> m_vecDungeons;
};

#endif
