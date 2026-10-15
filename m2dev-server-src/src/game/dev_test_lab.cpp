#include "stdafx.h"
#ifdef ENABLE_DEV_TEST_LAB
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
#include "common/emblem_rules.h"
#include <algorithm>
static_assert(GM_IMPLEMENTOR==DevTestLab::RequiredGMLevel,"GM test lab privilege must match server enum");

CDevTestLabManager::CDevTestLabManager()
{
}

CDevTestLabManager::~CDevTestLabManager()
{
    for (auto& pair : m_sessions)
    {
        PurgeKit(pair.second);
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
    return DevTestLab::IsLabMap(ch->GetMapIndex()) || m_sessions.find(ch->GetPlayerID()) != m_sessions.end();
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

    if (!DevTestLab::CanAccessLab(ch->GetGMLevel()))
    {
        SendInfo(ch, req.sequence, DevTestLab::StatusNotGM);
        return;
    }

    if(req.action!=DevTestLab::ActionEnter) {
        auto it=m_sessions.find(ch->GetPlayerID());
        if(it==m_sessions.end() || it->second.transfer!=DevTestLab::Active || it->second.mapIndex!=ch->GetMapIndex()) {SendInfo(ch,req.sequence,DevTestLab::StatusNotInLab);return;}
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

    if (!DevTestLab::CanAccessLab(ch->GetGMLevel()) || !ch->CanHandleItem() || ch->GetExchange() || ch->GetShop() || ch->GetShopOwner() || ch->IsOpenSafebox() || ch->IsDead()) {SendInfo(ch,seq,DevTestLab::StatusNotGM);return;}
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

    session.deadline=get_dword_time()+30000;
    ch->SaveExitLocation();
    m_sessions[ch->GetPlayerID()] = session;

    long warpX = DevTestLab::WorldX();
    long warpY = DevTestLab::WorldY();

    if(!ch->WarpSet(warpX, warpY, session.mapIndex)) {
        m_sessions.erase(ch->GetPlayerID());CDungeonManager::instance().Destroy(session.dungeonId);
        SendInfo(ch,seq,DevTestLab::StatusInvalid);return;
    }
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

    const auto savedMap=it->second.savedMapIndex;
    const auto savedX=it->second.savedX,savedY=it->second.savedY;
    // BeforeWarp removes kit before the warp Save; the map survives until arrival.
    if(!ch->WarpSet(savedX,savedY,savedMap)) {SendInfo(ch,seq,DevTestLab::StatusInvalid);return;}
    SendInfo(ch,seq,DevTestLab::StatusOk);
}

void CDevTestLabManager::PurgeKit(Session& session) {
    auto ids=std::move(session.itemIds);session.itemIds.clear();
    for(auto id:ids) if(auto* item=ITEM_MANAGER::instance().Find(id))
        if(item->IsDevTestLabItem()) ITEM_MANAGER::instance().RemoveItem(item,"DEV_LAB_CLEANUP");
}

void CDevTestLabManager::PurgeSessionMobs(Session& session)
{
    for (uint32_t vid : session.spawnedMobVids)
    {
        LPCHARACTER mob = CHARACTER_MANAGER::instance().Find(vid);
        if (mob && mob->GetMapIndex()==session.mapIndex)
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

    long baseX = DevTestLab::LabBaseX;
    long baseY = DevTestLab::LabBaseY;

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
            session.remainingMobs = uint16_t(session.spawnedMobVids.size());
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

    if(session.spawnedMobVids.empty()) {
        session.activeStation=DevTestLab::StationNone;
        sys_err("DevTestLab: station spawn failed pid=%u station=%u map=%ld",ch->GetPlayerID(),station,session.mapIndex);
        SendInfo(ch,seq,DevTestLab::StatusInvalid);return;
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

    if(kitTier>DevTestLab::KitPlus5 || ch->GetSkillGroup()<1 || ch->GetSkillGroup()>2) {SendInfo(ch,seq,DevTestLab::StatusInvalid);return;}
    auto& session=it->second;PurgeKit(session);
    const uint32_t weapons[4]={10,1000,10,7000};
    const uint32_t armors[4]={11200,11400,11600,11800};
    const auto job=ch->GetJob();
    if(job>=4) {SendInfo(ch,seq,DevTestLab::StatusInvalid);return;}
    auto give=[&](uint32_t vnum,bool seal) {
        auto* item=ITEM_MANAGER::instance().CreateItem(vnum,1);
        if(!item) return false;
        item->MarkDevTestLabItem();
        if(seal) {item->SetSocket(0,kitTier==DevTestLab::KitPlus5?5:0);item->SetSocket(1,1);}
        const int cell=seal?ch->GetEmptySealVaultCell():ch->GetEmptyInventory(item->GetSize());
        const BYTE window=seal?DRAGON_SOUL_INVENTORY:INVENTORY;
        if(cell<0 || !item->AddToCharacter(ch,TItemPos(window,cell))) {ITEM_MANAGER::instance().RemoveItem(item,"DEV_LAB_FULL");return false;}
        session.itemIds.push_back(item->GetID());return true;
    };
    const uint32_t core=205000+job*40+(ch->GetSkillGroup()-1)*20;
    // Equipment stays +0 in both kits; +0/+5 denotes the seal's feed level.
    if(!give(weapons[job],false) || !give(armors[job],false) || !give(core,true) || !give(core+1,true) || !give(205200,true)) {
        PurgeKit(session);SendInfo(ch,seq,DevTestLab::StatusInvalid);return;
    }
    SendInfo(ch,seq,DevTestLab::StatusOk);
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

    long baseX = DevTestLab::LabBaseX;
    long baseY = DevTestLab::LabBaseY;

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
    session.remainingMobs = uint16_t(session.spawnedMobVids.size());
    if(!session.remainingMobs) {
        session.dungeonStage=DevTestLab::DungeonFailed;
        SendInfo(ch,seq,DevTestLab::StatusInvalid);return;
    }
    SendInfo(ch, seq, DevTestLab::StatusOk);
}

void CDevTestLabManager::DungeonReset(LPCHARACTER ch, uint32_t seq)
{
    ResetLab(ch, seq);
}

void CDevTestLabManager::OnDamageDealt(LPCHARACTER ch, LPCHARACTER victim, int dam)
{
    if (!ch || !victim || dam<=0)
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
    session.totalDamage = DevTestLab::SaturatingAdd(session.totalDamage,uint32_t(dam));
    session.lastHitDamage = dam;
    if(session.hitCount<UINT16_MAX) ++session.hitCount;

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

    if(std::find(session.spawnedMobVids.begin(),session.spawnedMobVids.end(),uint32_t(victim->GetVID()))==session.spawnedMobVids.end()) return;
    long baseX = DevTestLab::LabBaseX;
    long baseY = DevTestLab::LabBaseY;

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
            if(!metin) {session.dungeonStage=DevTestLab::DungeonFailed;SendInfo(ch,0,DevTestLab::StatusInvalid);return;}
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
        if(!boss) {session.dungeonStage=DevTestLab::DungeonFailed;SendInfo(ch,0,DevTestLab::StatusInvalid);return;}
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

void CDevTestLabManager::BeforeWarp(LPCHARACTER ch,int32_t targetMap) {
    auto it=m_sessions.find(ch->GetPlayerID());if(it==m_sessions.end())return;
    auto& session=it->second;
    PurgeKit(session);
    session.transfer=targetMap==session.mapIndex?DevTestLab::Entering:DevTestLab::Leaving;
    session.deadline=get_dword_time()+30000;
}
void CDevTestLabManager::OnCharacterDisconnect(LPCHARACTER ch) {
    if(!ch)return;
    auto it=m_sessions.find(ch->GetPlayerID());if(it==m_sessions.end())return;
    auto& session=it->second;
    if(DevTestLab::KeepDuringTransfer(session.transfer) || ch->GetMapIndex()!=session.mapIndex) return;
    PurgeKit(session);
    ch->SetWarpLocationPixels(session.savedMapIndex,session.savedX,session.savedY);
#ifdef ENABLE_AUTO_RECONNECT
    ch->SuppressReconnect();
#endif
    session.transfer=DevTestLab::Closing;
}
void CDevTestLabManager::OnEnterGame(LPCHARACTER ch) {
    if(!ch)return;
    auto it=m_sessions.find(ch->GetPlayerID());
    if(it==m_sessions.end()) {
        if(DevTestLab::IsLabMap(ch->GetMapIndex())) {
            const auto empire=ch->GetEmpire();
            if(empire>=1 && empire<=3) ch->WarpSet(EMPIRE_START_X(empire),EMPIRE_START_Y(empire),EMPIRE_START_MAP(empire));
            else if(ch->GetDesc())ch->GetDesc()->SetPhase(PHASE_CLOSE);
        }
        return;
    }
    auto& session=it->second;
    if(ch->GetMapIndex()==session.mapIndex && DevTestLab::CanAccessLab(ch->GetGMLevel())) {
        session.transfer=DevTestLab::Active;session.deadline=0;
        SendInfo(ch,0,DevTestLab::StatusOk);return;
    }
    if(ch->GetMapIndex()==session.mapIndex) {
        session.transfer=DevTestLab::Active;
        if(ch->GetDesc()) ch->GetDesc()->SetPhase(PHASE_CLOSE);
        return;
    }
    PurgeKit(session);PurgeSessionMobs(session);
    const auto dungeon=session.dungeonId;m_sessions.erase(it);
    if(dungeon)CDungeonManager::instance().Destroy(dungeon);
    SendInfo(ch,0,DevTestLab::StatusOk);
}
void CDevTestLabManager::Update(uint32_t now) {
    for(auto it=m_sessions.begin();it!=m_sessions.end();) {
        auto& session=it->second;
        auto* ch=CHARACTER_MANAGER::instance().FindByPID(it->first);
        // Wait until Dead() has completed its phase/event changes before reviving and returning.
        if (ch && ch->GetDesc() && ch->IsDead() && session.transfer==DevTestLab::Active && ch->GetMapIndex()==session.mapIndex) {
            ch->GetDesc()->SetPhase(PHASE_GAME);
            ch->SetPosition(POS_STANDING);
            ch->PointChange(POINT_HP,ch->GetMaxHP()-ch->GetHP());
            ch->PointChange(POINT_SP,ch->GetMaxSP()-ch->GetSP());
            ch->StartRecoveryEvent();
            Exit(ch,0);
        }
        const bool timedOut=session.deadline && int32_t(now-session.deadline)>=0;
        if((session.transfer==DevTestLab::Closing || timedOut) && (!ch || ch->GetMapIndex()!=session.mapIndex)) {
            PurgeKit(session);PurgeSessionMobs(session);
            const auto dungeon=session.dungeonId;it=m_sessions.erase(it);
            if(dungeon)CDungeonManager::instance().Destroy(dungeon);
        } else ++it;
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

#endif // ENABLE_DEV_TEST_LAB
