#pragma once
#include "common/dev_test_lab.h"
#include "singleton.h"
#include <unordered_map>
#include <vector>

class CHARACTER;
typedef class CHARACTER* LPCHARACTER;

class CDevTestLabManager : public singleton<CDevTestLabManager>
{
public:
    CDevTestLabManager();
    virtual ~CDevTestLabManager();

    void HandleRequest(LPCHARACTER ch, const DevTestLab::Request& req);
    void Enter(LPCHARACTER ch, uint32_t seq);
    void Exit(LPCHARACTER ch, uint32_t seq);
    void SpawnStation(LPCHARACTER ch, uint8_t station, uint8_t param, uint32_t seq);
    void ResetLab(LPCHARACTER ch, uint32_t seq);
    void LoadKit(LPCHARACTER ch, uint8_t kitTier, uint32_t seq);
    void DungeonStart(LPCHARACTER ch, uint32_t seq);
    void DungeonReset(LPCHARACTER ch, uint32_t seq);

    void OnDamageDealt(LPCHARACTER ch, LPCHARACTER victim, int dam);
    void OnMonsterKilled(LPCHARACTER ch, LPCHARACTER victim);
    void OnCharacterDisconnect(LPCHARACTER ch);

    void OnEnterGame(LPCHARACTER ch);
    void BeforeWarp(LPCHARACTER ch,int32_t targetMap);
    void Update(uint32_t now);
    bool IsInLab(LPCHARACTER ch) const;
    void SendInfo(LPCHARACTER ch, uint32_t seq, uint8_t status);

private:
    struct Session {
        uint8_t transfer=DevTestLab::Entering;
        uint32_t deadline=0;
        std::vector<uint32_t> itemIds;
        uint32_t dungeonId = 0;
        long mapIndex = 0;
        long savedMapIndex = 0;
        long savedX = 0;
        long savedY = 0;
        uint8_t activeStation = DevTestLab::StationNone;
        uint8_t dungeonStage = DevTestLab::DungeonIdle;
        uint32_t totalDamage = 0;
        uint32_t lastHitDamage = 0;
        uint16_t hitCount = 0;
        uint32_t firstHitTime = 0;
        uint32_t lastHitTime = 0;
        uint32_t dps = 0;
        uint16_t remainingMobs = 0;
        std::vector<uint32_t> spawnedMobVids;
    };

    void PurgeKit(Session& session);
    void PurgeSessionMobs(Session& session);

    std::unordered_map<uint32_t, Session> m_sessions; // Keyed by Player ID
};
