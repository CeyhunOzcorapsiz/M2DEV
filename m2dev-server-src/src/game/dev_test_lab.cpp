#include "stdafx.h"
#include "constants.h"
#include "utils.h"
#include "config.h"
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "dungeon.h"
#include "item.h"
#include "item_manager.h"
#include "sectree_manager.h"
#include "start_position.h"
#include "dev_test_lab.h"

CDevTestLabManager::CDevTestLabManager()
{
}

CDevTestLabManager::~CDevTestLabManager()
{
    for (auto& pair : m_sessions)
    {
        PurgeSessionMobs(pair.second);
        if (pair.second.dungeonId)
        {
            CDungeonManager::instance().Destroy(pair.second.dungeonId);
        }
    }
    m_sessions.clear();
}

bool CDevTestLabManager::IsInLab(LPCHARACTER ch) const
{
    if (!ch)
        return false;
    return m_sessions.find(ch->GetPlayerID()) != m_sessions.end();
}

void CDevTestLabManager::HandleRequest(LPCHARACTER ch, const DevTestLab::Request& req)
{
    if (!ch || !ch->GetDesc())
        return;

    if (!DevTestLab::Valid(req))
    {
        SendInfo(ch, req.sequence, DevTestLab::StatusInvalid);
        return;
    }

    if (ch->GetGMLevel() <= GM_PLAYER)
    {
        SendInfo(ch, req.sequence, DevTestLab::StatusNotGM);
        return;
    }

    switch (req.action)
    {
        case DevTestLab::ActionEnter:
            Enter(ch, req.sequence);
            break;
        case DevTestLab::ActionExit:
            Exit(ch, req.sequence);
            break;
        case DevTestLab::ActionSpawnStation:
            SpawnStation(ch, req.station, req.param, req.sequence);
            break;
        case DevTestLab::ActionReset:
            ResetLab(ch, req.sequence);
            break;
        case DevTestLab::ActionLoadKit:
            LoadKit(ch, req.param, req.sequence);
            break;
        case DevTestLab::ActionDungeonStart:
            DungeonStart(ch, req.sequence);
            break;
        case DevTestLab::ActionDungeonReset:
            DungeonReset(ch, req.sequence);
            break;
        default:
            SendInfo(ch, req.sequence, DevTestLab::StatusInvalid);
            break;
    }
}

void CDevTestLabManager::Enter(LPCHARACTER ch, uint32_t seq)
{
    if (!ch)
        return;

    if (IsInLab(ch))
    {
        SendInfo(ch, seq, DevTestLab::StatusAlreadyInLab);
        return;
    }

    LPDUNGEON pDungeon = CDungeonManager::instance().Create(DevTestLab::LabMapIndex);
    if (!pDungeon)
    {
        sys_err("DevTestLab: Failed to create private map for player %s (%u)", ch->GetName(), ch->GetPlayerID());
        SendInfo(ch, seq, DevTestLab::StatusInvalid);
        return;
    }

    Session session;
    session.dungeonId = pDungeon->GetId();
    session.mapIndex = pDungeon->GetMapIndex();
    session.savedMapIndex = ch->GetMapIndex();
    session.savedX = ch->GetX();
    session.savedY = ch->GetY();

    m_sessions[ch->GetPlayerID()] = session;

    long warpX = DevTestLab::LabBaseX * 100 + DevTestLab::CenterX * 100;
    long warpY = DevTestLab::LabBaseY * 100 + DevTestLab::CenterY * 100;

    ch->WarpSet(warpX, warpY, session.mapIndex);
    SendInfo(ch, seq, DevTestLab::StatusOk);
}

void CDevTestLabManager::Exit(LPCHARACTER ch, uint32_t seq)
{
    if (!ch)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it == m_sessions.end())
    {
        SendInfo(ch, seq, DevTestLab::StatusNotInLab);
        return;
    }

    Session session = it->second;
    PurgeSessionMobs(session);

    if (session.dungeonId)
    {
        CDungeonManager::instance().Destroy(session.dungeonId);
    }

    m_sessions.erase(it);

    if (session.savedMapIndex > 0 && session.savedX > 0 && session.savedY > 0)
    {
        ch->WarpSet(session.savedX, session.savedY, session.savedMapIndex);
    }
    else
    {
        ch->ExitToSavedLocation();
    }

    SendInfo(ch, seq, DevTestLab::StatusOk);
}

void CDevTestLabManager::PurgeSessionMobs(Session& session)
{
    for (uint32_t vid : session.spawnedMobVids)
    {
        LPCHARACTER mob = CHARACTER_MANAGER::instance().Find(vid);
        if (mob)
        {
            M2_DESTROY_CHARACTER(mob);
        }
    }
    session.spawnedMobVids.clear();
    session.remainingMobs = 0;
}

void CDevTestLabManager::SpawnStation(LPCHARACTER ch, uint8_t station, uint8_t param, uint32_t seq)
{
    if (!ch)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it == m_sessions.end())
    {
        SendInfo(ch, seq, DevTestLab::StatusNotInLab);
        return;
    }

    Session& session = it->second;
    PurgeSessionMobs(session);

    session.activeStation = station;
    session.dungeonStage = DevTestLab::DungeonIdle;
    session.totalDamage = 0;
    session.lastHitDamage = 0;
    session.hitCount = 0;
    session.firstHitTime = 0;
    session.lastHitTime = 0;
    session.dps = 0;

    long baseX = DevTestLab::LabBaseX * 100;
    long baseY = DevTestLab::LabBaseY * 100;

    switch (station)
    {
        case DevTestLab::StationDummySingle:
        {
            uint32_t dummyVnum = (param == DevTestLab::ArmorHigh) ? DevTestLab::VnumDummyHighDef : DevTestLab::VnumDummyLowDef;
            LPCHARACTER dummy = CHARACTER_MANAGER::instance().SpawnMob(dummyVnum, session.mapIndex, baseX + 126 * 100, baseY + 140 * 100, 0);
            if (dummy)
            {
                if (param == DevTestLab::ArmorMid)
                    dummy->PointChange(POINT_DEF_GRADE, 150);
                else if (param == DevTestLab::ArmorHigh)
                    dummy->PointChange(POINT_DEF_GRADE, 500);

                session.spawnedMobVids.push_back(dummy->GetVID());
            }
            break;
        }

        case DevTestLab::StationMobPack:
        {
            int offsets[5][2] = { {0, 0}, {-2, -2}, {2, -2}, {-2, 2}, {2, 2} };
            for (int i = 0; i < 5; ++i)
            {
                LPCHARACTER mob = CHARACTER_MANAGER::instance().SpawnMob(DevTestLab::VnumMobPack, session.mapIndex,
                    baseX + (110 + offsets[i][0]) * 100, baseY + (126 + offsets[i][1]) * 100, 0);
                if (mob)
                {
                    session.spawnedMobVids.push_back(mob->GetVID());
                }
            }
            session.remainingMobs = 5;
            break;
        }

        case DevTestLab::StationMetin:
        {
            LPCHARACTER metin = CHARACTER_MANAGER::instance().SpawnMob(DevTestLab::VnumMetinStone, session.mapIndex,
                baseX + 142 * 100, baseY + 126 * 100, 0);
            if (metin)
            {
                session.spawnedMobVids.push_back(metin->GetVID());
                session.remainingMobs = 1;
            }
            break;
        }

        case DevTestLab::StationBoss:
        {
            LPCHARACTER boss = CHARACTER_MANAGER::instance().SpawnMob(DevTestLab::VnumBoss, session.mapIndex,
                baseX + 126 * 100, baseY + 110 * 100, 0);
            if (boss)
            {
                session.spawnedMobVids.push_back(boss->GetVID());
                session.remainingMobs = 1;
            }
            break;
        }

        case DevTestLab::StationVFXCorner:
        {
            LPCHARACTER beacon = CHARACTER_MANAGER::instance().SpawnMob(DevTestLab::VnumVFXBeacon, session.mapIndex,
                baseX + 140 * 100, baseY + 140 * 100, 0);
            if (beacon)
            {
                session.spawnedMobVids.push_back(beacon->GetVID());
            }
            break;
        }

        default:
            break;
    }

    SendInfo(ch, seq, DevTestLab::StatusOk);
}

void CDevTestLabManager::ResetLab(LPCHARACTER ch, uint32_t seq)
{
    if (!ch)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it == m_sessions.end())
    {
        SendInfo(ch, seq, DevTestLab::StatusNotInLab);
        return;
    }

    Session& session = it->second;
    PurgeSessionMobs(session);

    session.activeStation = DevTestLab::StationNone;
    session.dungeonStage = DevTestLab::DungeonIdle;
    session.totalDamage = 0;
    session.lastHitDamage = 0;
    session.hitCount = 0;
    session.firstHitTime = 0;
    session.lastHitTime = 0;
    session.dps = 0;

    SendInfo(ch, seq, DevTestLab::StatusOk);
}

void CDevTestLabManager::LoadKit(LPCHARACTER ch, uint8_t kitTier, uint32_t seq)
{
    if (!ch)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it == m_sessions.end())
    {
        SendInfo(ch, seq, DevTestLab::StatusNotInLab);
        return;
    }

    // Equipment and test items according to job and tier
    uint32_t weaponVnum = 10;
    uint32_t armorVnum = 11200;

    BYTE job = ch->GetJob();
    if (kitTier == DevTestLab::KitPlus5)
    {
        switch (job)
        {
            case 0: weaponVnum = 289; armorVnum = 11299; break; // Warrior: Battle Sword+9, Black Steel+9
            case 1: weaponVnum = 1109; armorVnum = 11499; break; // Ninja: Dragon Knife+9, Ninja Steel+9
            case 2: weaponVnum = 159; armorVnum = 11699; break; // Sura: Exorcism+9, Sura Steel+9
            case 3: weaponVnum = 7149; armorVnum = 11899; break; // Shaman: Salvation Fan+9, Shaman Steel+9
            default: break;
        }
    }
    else
    {
        switch (job)
        {
            case 0: weaponVnum = 10; armorVnum = 11200; break;
            case 1: weaponVnum = 1000; armorVnum = 11400; break;
            case 2: weaponVnum = 10; armorVnum = 11600; break;
            case 3: weaponVnum = 7000; armorVnum = 11800; break;
            default: break;
        }
    }

    auto giveTestItem = [ch](uint32_t vnum, int count) {
        LPITEM item = ITEM_MANAGER::instance().CreateItem(vnum, count);
        if (item)
        {
            // Economy isolation flags: strictly non-tradable, non-save, non-drop, non-sell
            item->SetFlag(item->GetFlag() | ITEM_FLAG_ANTISAVE | ITEM_FLAG_ANTIDROP | ITEM_FLAG_ANTISELL | ITEM_FLAG_ANTIGIVE);
            ch->AutoGiveItem(item);
        }
    };

    giveTestItem(weaponVnum, 1);
    giveTestItem(armorVnum, 1);
    giveTestItem(59000, 100);  // Seal Dust
    giveTestItem(205500, 5);   // Power Draft
    giveTestItem(205510, 5);   // Inscription Ink

    SendInfo(ch, seq, DevTestLab::StatusOk);
}

void CDevTestLabManager::DungeonStart(LPCHARACTER ch, uint32_t seq)
{
    if (!ch)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it == m_sessions.end())
    {
        SendInfo(ch, seq, DevTestLab::StatusNotInLab);
        return;
    }

    Session& session = it->second;
    PurgeSessionMobs(session);

    session.activeStation = DevTestLab::StationNone;
    session.dungeonStage = DevTestLab::DungeonStage1_MobPack;
    session.totalDamage = 0;
    session.lastHitDamage = 0;
    session.hitCount = 0;
    session.firstHitTime = 0;
    session.lastHitTime = 0;
    session.dps = 0;

    long baseX = DevTestLab::LabBaseX * 100;
    long baseY = DevTestLab::LabBaseY * 100;

    // Stage 1: 5 mobs
    int offsets[5][2] = { {0, 0}, {-2, -2}, {2, -2}, {-2, 2}, {2, 2} };
    for (int i = 0; i < 5; ++i)
    {
        LPCHARACTER mob = CHARACTER_MANAGER::instance().SpawnMob(DevTestLab::VnumMobPack, session.mapIndex,
            baseX + (126 + offsets[i][0]) * 100, baseY + (135 + offsets[i][1]) * 100, 0);
        if (mob)
        {
            session.spawnedMobVids.push_back(mob->GetVID());
        }
    }
    session.remainingMobs = 5;

    SendInfo(ch, seq, DevTestLab::StatusOk);
}

void CDevTestLabManager::DungeonReset(LPCHARACTER ch, uint32_t seq)
{
    ResetLab(ch, seq);
}

void CDevTestLabManager::OnDamageDealt(LPCHARACTER ch, LPCHARACTER victim, int dam)
{
    if (!ch || !victim)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it == m_sessions.end())
        return;

    Session& session = it->second;
    if (victim->GetMapIndex() != session.mapIndex)
        return;

    uint32_t now = get_dword_time();
    if (!session.firstHitTime)
        session.firstHitTime = now;

    session.lastHitTime = now;
    session.totalDamage += dam;
    session.lastHitDamage = dam;
    session.hitCount++;

    uint32_t elapsed = now - session.firstHitTime;
    session.dps = DevTestLab::CalculateDPS(session.totalDamage, elapsed);

    // Send update periodically (every 5 hits or if substantial damage)
    if (session.hitCount % 3 == 0)
    {
        SendInfo(ch, 0, DevTestLab::StatusOk);
    }
}

void CDevTestLabManager::OnMonsterKilled(LPCHARACTER ch, LPCHARACTER victim)
{
    if (!ch || !victim)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it == m_sessions.end())
        return;

    Session& session = it->second;
    if (victim->GetMapIndex() != session.mapIndex)
        return;

    long baseX = DevTestLab::LabBaseX * 100;
    long baseY = DevTestLab::LabBaseY * 100;

    if (session.dungeonStage == DevTestLab::DungeonStage1_MobPack)
    {
        if (session.remainingMobs > 0)
            session.remainingMobs--;

        if (session.remainingMobs == 0)
        {
            // Stage 1 clear -> Stage 2: Metin Stone
            session.dungeonStage = DevTestLab::DungeonStage2_Metin;
            LPCHARACTER metin = CHARACTER_MANAGER::instance().SpawnMob(DevTestLab::VnumMetinStone, session.mapIndex,
                baseX + 126 * 100, baseY + 135 * 100, 0);
            if (metin)
            {
                session.spawnedMobVids.push_back(metin->GetVID());
                session.remainingMobs = 1;
            }
            SendInfo(ch, 0, DevTestLab::StatusOk);
        }
    }
    else if (session.dungeonStage == DevTestLab::DungeonStage2_Metin)
    {
        // Stage 2 clear -> Stage 3: Boss
        session.dungeonStage = DevTestLab::DungeonStage3_Boss;
        LPCHARACTER boss = CHARACTER_MANAGER::instance().SpawnMob(DevTestLab::VnumBoss, session.mapIndex,
            baseX + 126 * 100, baseY + 135 * 100, 0);
        if (boss)
        {
            session.spawnedMobVids.push_back(boss->GetVID());
            session.remainingMobs = 1;
        }
        SendInfo(ch, 0, DevTestLab::StatusOk);
    }
    else if (session.dungeonStage == DevTestLab::DungeonStage3_Boss)
    {
        // Stage 3 clear -> Complete!
        session.dungeonStage = DevTestLab::DungeonCompleted;
        session.remainingMobs = 0;
        SendInfo(ch, 0, DevTestLab::StatusOk);
    }
}

void CDevTestLabManager::OnCharacterDisconnect(LPCHARACTER ch)
{
    if (!ch)
        return;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it != m_sessions.end())
    {
        PurgeSessionMobs(it->second);
        if (it->second.dungeonId)
        {
            CDungeonManager::instance().Destroy(it->second.dungeonId);
        }
        m_sessions.erase(it);
    }
}

void CDevTestLabManager::SendInfo(LPCHARACTER ch, uint32_t seq, uint8_t status)
{
    if (!ch || !ch->GetDesc())
        return;

    DevTestLab::Info info;
    info.sequence = seq;
    info.status = status;

    auto it = m_sessions.find(ch->GetPlayerID());
    if (it != m_sessions.end())
    {
        info.inLab = 1;
        info.activeStation = it->second.activeStation;
        info.dungeonStage = it->second.dungeonStage;
        info.dps = it->second.dps;
        info.totalDamage = it->second.totalDamage;
        info.lastHitDamage = it->second.lastHitDamage;
        info.hitCount = it->second.hitCount;
        info.remainingMobs = it->second.remainingMobs;
    }
    else
    {
        info.inLab = 0;
    }

    ch->GetDesc()->Packet(&info, sizeof(info));
}
