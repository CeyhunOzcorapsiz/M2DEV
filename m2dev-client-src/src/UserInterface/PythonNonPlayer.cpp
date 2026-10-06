#include "stdafx.h"
#include <memory>
#include "EterBase/lzo.h"
#include "PackLib/PackManager.h"
#include "pythonnonplayer.h"
#include "InstanceBase.h"
#include "PythonCharacterManager.h"

bool CPythonNonPlayer::LoadNonPlayerData(const char* fileName)
{
    static DWORD keys[4] = {4813894, 18955, 552631, 6822045};
    TPackFile file;
    if (!CPackManager::Instance().GetFile(fileName, file))
        return false;

    mob_proto::Header header;
    if (!mob_proto::ValidateFile(file.data(), file.size(), header))
    {
        TraceError("Invalid mob proto header: %s", fileName);
        return false;
    }
    // CLZO retains a pointer to this input until zObj is destroyed.
    std::vector<BYTE> compressed(file.begin() + sizeof(header), file.end());
    CLZObject zObj;
    if (!CLZO::Instance().Decompress(zObj, compressed.data(), keys))
        return false;
    const auto recordSize = mob_proto::RecordSize(header.magic);
    if (zObj.GetSize() != header.count * recordSize)
        return false;

    std::map<DWORD, std::unique_ptr<TMobTable>> decoded;
    for (DWORD i = 0; i < header.count; ++i)
    {
        auto row = std::make_unique<TMobTable>();
        if (!mob_proto::DecodeRecord(zObj.GetBuffer() + i * recordSize, recordSize, header.magic, *row) ||
            !row->dwVnum || !row->bLevel || decoded.count(row->dwVnum))
        {
            TraceError("Invalid or duplicate mob proto row: %s, row %u", fileName, i);
            return false;
        }
        const DWORD vnum = row->dwVnum;
        decoded.emplace(vnum, std::move(row));
    }
    for (auto& entry : decoded)
    {
        auto it = m_NonPlayerDataMap.find(entry.first);
        if (it != m_NonPlayerDataMap.end())
        {
            delete it->second;
            it->second = entry.second.release();
        }
        else
            m_NonPlayerDataMap.emplace(entry.first, entry.second.release());
    }
    return true;
}

bool CPythonNonPlayer::GetName(DWORD dwVnum, const char ** c_pszName)
{
	const TMobTable * p = GetTable(dwVnum);

	if (!p)
		return false;

	*c_pszName = p->szLocaleName;

	return true;
}

bool CPythonNonPlayer::GetInstanceType(DWORD dwVnum, BYTE* pbType)
{
	const TMobTable * p = GetTable(dwVnum);

	// dwVnum를 찾을 수 없으면 플레이어 캐릭터로 간주 한다. 문제성 코드 -_- [cronan]
	if (!p)
		return false;

	*pbType=p->bType;
	
	return true;
}

const CPythonNonPlayer::TMobTable * CPythonNonPlayer::GetTable(DWORD dwVnum)
{
	TNonPlayerDataMap::iterator itor = m_NonPlayerDataMap.find(dwVnum);

	if (itor == m_NonPlayerDataMap.end())
		return NULL;

	return itor->second;
}

BYTE CPythonNonPlayer::GetEventType(DWORD dwVnum)
{
	const TMobTable * p = GetTable(dwVnum);

	if (!p)
	{
		//Tracef("CPythonNonPlayer::GetEventType - Failed to find virtual number\n");
		return ON_CLICK_EVENT_NONE;
	}

	return p->bOnClickType;
}

BYTE CPythonNonPlayer::GetEventTypeByVID(DWORD dwVID)
{
	CInstanceBase * pInstance = CPythonCharacterManager::Instance().GetInstancePtr(dwVID);

	if (NULL == pInstance)
	{
		//Tracef("CPythonNonPlayer::GetEventTypeByVID - There is no Virtual Number\n");
		return ON_CLICK_EVENT_NONE;
	}

	WORD dwVnum = pInstance->GetVirtualNumber();
	return GetEventType(dwVnum);
}

const char*	CPythonNonPlayer::GetMonsterName(DWORD dwVnum)
{	
	const CPythonNonPlayer::TMobTable * c_pTable = GetTable(dwVnum);
	if (!c_pTable)
	{
		static const char* sc_szEmpty="";
		return sc_szEmpty;
	}

	return c_pTable->szLocaleName;
}

DWORD CPythonNonPlayer::GetMonsterColor(DWORD dwVnum)
{
	const CPythonNonPlayer::TMobTable * c_pTable = GetTable(dwVnum);
	if (!c_pTable)
		return 0;

	return c_pTable->dwMonsterColor;
}

void CPythonNonPlayer::GetMatchableMobList(int iLevel, int iInterval, TMobTableList * pMobTableList)
{
/*
	pMobTableList->clear();

	TNonPlayerDataMap::iterator itor = m_NonPlayerDataMap.begin();
	for (; itor != m_NonPlayerDataMap.end(); ++itor)
	{
		TMobTable * pMobTable = itor->second;

		int iLowerLevelLimit = iLevel-iInterval;
		int iUpperLevelLimit = iLevel+iInterval;

		if ((pMobTable->abLevelRange[0] >= iLowerLevelLimit && pMobTable->abLevelRange[0] <= iUpperLevelLimit) ||
			(pMobTable->abLevelRange[1] >= iLowerLevelLimit && pMobTable->abLevelRange[1] <= iUpperLevelLimit))
		{
			pMobTableList->push_back(pMobTable);
		}
	}
*/
}

void CPythonNonPlayer::Clear()
{
}

void CPythonNonPlayer::Destroy()
{
	for (TNonPlayerDataMap::iterator itor=m_NonPlayerDataMap.begin(); itor!=m_NonPlayerDataMap.end(); ++itor)
	{
		delete itor->second;
	}
	m_NonPlayerDataMap.clear();
}

CPythonNonPlayer::CPythonNonPlayer()
{
	Clear();
}

CPythonNonPlayer::~CPythonNonPlayer(void)
{
	Destroy();
}