#pragma once
#ifdef ENABLE_EMBLEM_V2
#include "common/emblem_rules.h"
#include "common/emblem_packets.h"
#include <unordered_map>
#include <vector>

class CHARACTER;
typedef CHARACTER* LPCHARACTER;

// Mühür motoru (Revizyon 05). State is per player, in memory only, and is cleared on
// death, warp and logout. Engine damage never re-enters the engine (no proc recursion).
class CEmblemEngine : public singleton<CEmblemEngine>
{
public:
	struct Mark {uint32_t expire=0;uint8_t stacks=0;uint8_t reagents=0;int64_t recorded=0;uint8_t gen=0;};
	struct Field {uint8_t kind=0;uint32_t start=0,expire=0,nextTick=0;int32_t x=0,y=0,x2=0,y2=0;uint16_t radius=0;uint8_t gen=0;uint32_t vid=0;};
	struct Event {uint32_t at=0;uint8_t kind=0;uint32_t vid=0;int32_t x=0,y=0,x2=0,y2=0;int32_t amount=0;uint8_t gen=0;};
	struct Player {
		LPCHARACTER ch=nullptr;
		Emblem::Build build;
		uint32_t equippedAt=0;
		uint8_t stacks=0;uint32_t stacksExpire=0;
		// Tempo
		uint32_t tempoCast=0,tempoVid=0;uint8_t tempoMask=0;bool tempoTwin=false;
		// Hunter
		int32_t lastX=0,lastY=0;uint32_t lastFocus=0;
		// Soul Cage / Life Current / generic charges
		uint32_t empoweredUntil=0;int64_t charge=0;bool shieldMode=false;
		std::unordered_map<uint32_t,Mark> marks;   // victim VID -> mark
		std::unordered_map<uint32_t,uint32_t> links;// ally PID -> expire
		std::vector<Field> fields;                  // rings, lines, traps, shadows, spirits
		std::vector<Event> events;                  // delayed hits
		// Oaths
		Emblem::HarmonyState harmony;Emblem::PatienceState patience;bool patienceArmed=false;
		uint32_t lastPotion=0;bool potionUsed=false;uint32_t lastHitTaken=0;bool everHit=false;
		int64_t roadAccum=0;uint8_t roadSteps=0;int32_t roadX=0,roadY=0;
		uint8_t insight=0;uint32_t insightExpire=0,lastBossHitTaken=0,lastBossEngage=0;
		int64_t shieldPool=0;uint32_t shieldExpire=0;
		uint8_t lastSkillSchool=0xFF;uint32_t lastSkill=0,lastSkillAt=0;
		uint32_t patienceBoost=0,roadBoostUntil=0,nextTick=0,lastBossVid=0,insightGain=0;uint8_t roadBoostSteps=0,cycle=0;
		int64_t bondTaken=0;uint8_t bondStacks=0;
		std::unordered_map<uint32_t,int> cooldownMs; // last computed cooldown per skill (Wind ring refund)
		uint32_t companionNext=0,explorerNext=0,hourFrom=0,hourUntil=0;
		uint32_t lastStateSig=0;
	};

	CEmblemEngine() = default;
	virtual ~CEmblemEngine() = default;

	void Refresh(LPCHARACTER ch);               // seals changed (equip, feed, loadout, login)
	void Remove(LPCHARACTER ch);                // logout / destroy
	void Clear(LPCHARACTER ch);                 // death / warp: transient state only
	void ModifyCast(LPCHARACTER ch, uint32_t skill, int& cooldownMs, int& sp);
	void OnSkillCast(LPCHARACTER ch, uint32_t skill, LPCHARACTER victim);
	int  OnDealDamage(LPCHARACTER ch, LPCHARACTER victim, int dam, int type);
	int  OnTakeDamage(LPCHARACTER ch, LPCHARACTER attacker, int dam, int type);
	void OnPotion(LPCHARACTER ch);
	void OnInput(LPCHARACTER ch, const EmblemNet::Input& input);
	void Pulse();                               // 250 ms server tick
	bool CompanionActive(LPCHARACTER ch, int8_t role); // K11 role worn and a pet summoned
	int  LootRange(LPCHARACTER ch);             // K18 base looting range (Toplayıcı extends it)
	void OnStageCleared(LPCHARACTER ch, bool inTime); // K17 goal reached (Saat oath)

private:
	Player* Get(LPCHARACTER ch);
	void Build(Player& p);
	int  Base(LPCHARACTER ch, uint8_t school) const;
	int  SkillBase(LPCHARACTER ch, uint8_t school) const;  // typical trigger-skill hit
	uint8_t Cap(const Player& p, uint8_t school) const;
	uint8_t CoreFeed(const Player& p) const;
	Emblem::Resonance Res(const Player& p, uint8_t school) const;
	bool Hit(LPCHARACTER ch, LPCHARACTER victim, int dam, uint8_t school);
	template <class F> void ForTargets(LPCHARACTER ch, int32_t x, int32_t y, int radius, int cap, F&& f);
	void Fx(LPCHARACTER ch, uint16_t effect, uint32_t vid, int32_t x, int32_t y, uint16_t radius);
	void SendState(Player& p, bool force = false);
	void ProcessEvent(Player& p, const Event& e);
	void ProcessFields(Player& p, uint32_t now);
	void ProcessOaths(Player& p, uint32_t now);
	void ProcessCompanion(Player& p, uint32_t now);
	void Detonate(Player& p, Field& f, uint32_t now);
	bool OathKept(const Player& p, uint8_t oath, uint32_t now) const;

	std::unordered_map<uint32_t, Player> m_players; // PID
	int m_guard = 0;
};
#endif
