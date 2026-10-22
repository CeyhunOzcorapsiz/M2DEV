#pragma once
#ifdef ENABLE_RUNE_CIRCLE
#include "common/rune_rules.h"
#include "common/rune_packets.h"
#include <unordered_map>
#include <vector>

class CHARACTER;
typedef CHARACTER* LPCHARACTER;

// Rün Çemberi motoru (K29). Rules live in common/rune_rules.h; this side feeds game events,
// executes the fires with the action library and keeps short-lived world state (burns, delayed
// hits, orbs, rings, shields). Engine damage never re-enters the engine.
class CRuneEngine : public singleton<CRuneEngine>
{
public:
	struct Burn {uint32_t vid=0,until=0,next=0;int32_t tick=0;uint16_t spread=0;};
	struct Delayed {uint32_t at=0,vid=0;int32_t dam=0;uint16_t second=0;};
	struct Orb {int32_t x=0,y=0;uint32_t until=0;int32_t sp=0;};
	struct Ring {int32_t x=0,y=0;uint32_t until=0,next=0;uint16_t radius=0,slow=0;uint8_t essence=0;};
	struct Player {
		LPCHARACTER ch=nullptr;
		Rune::Circle circle;
		uint32_t itemId[Rune::SlotCount]{};
		uint16_t skillRune[Rune::SlotCount]{};        // per attack skill index of the subclass
		uint16_t pickRadius=150;
		std::vector<Burn> burns;std::vector<Delayed> delayed;std::vector<Orb> orbs;std::vector<Ring> rings;
		std::unordered_map<uint32_t,uint32_t> exposed; // victim VID -> expire (Pull Stone awakened)
		uint16_t exposedBps=0;
		uint32_t lastVictim=0,flushAt=0,stateAt=0;bool dirty=false,stateDirty=true;
		int32_t eventX=0,eventY=0;bool eventPos=false;  // where the current event happened (dead victims)
	};
	struct Shield {int64_t pool=0;uint32_t until=0,owner=0;int32_t retort=0;};
	// Crits, kills and dodges arrive from inside CHARACTER::Damage/Dead; they run on the next tick
	// so no rune ever hits a character whose damage is still being resolved.
	struct Pending {uint32_t pid=0,vid=0;int32_t x=0,y=0;Rune::Trigger trigger=Rune::Trigger::None;};

	void Refresh(LPCHARACTER ch);              // runes changed (place, remove, login, skill group)
	void Remove(LPCHARACTER ch);               // logout: flush xp
	void Clear(LPCHARACTER ch);                // death / warp: transient world state only
	void OnCrit(LPCHARACTER ch, LPCHARACTER victim);
	void OnKill(LPCHARACTER ch, LPCHARACTER victim);
	void OnDodgeOrBlock(LPCHARACTER ch);
	void OnSkillCast(LPCHARACTER ch, uint32_t skill, LPCHARACTER victim);
	void OnStageCleared(LPCHARACTER ch);
	int  OnDealDamage(LPCHARACTER ch, LPCHARACTER victim, int dam);
	int  OnTakeDamage(LPCHARACTER ch, LPCHARACTER attacker, int dam);
	void Pulse();                              // 250 ms server tick
	bool Busy() const { return m_guard > 0; }

private:
	Player* Get(LPCHARACTER ch);
	void Build(Player& p);
	void Dispatch(Player& p, Rune::Trigger t, LPCHARACTER victim);
	void Execute(Player& p, const Rune::Fire& f, LPCHARACTER victim, Rune::Fires& chain, uint32_t now);
	void Apply(Player& p, uint8_t slot, uint8_t depth, const Rune::Effect& e, LPCHARACTER victim, Rune::Fires& chain, uint32_t now);
	int  Base(LPCHARACTER ch) const;
	bool Hit(LPCHARACTER ch, LPCHARACTER victim, int dam);
	template <class F> void ForTargets(LPCHARACTER ch, int32_t x, int32_t y, int radius, int cap, uint32_t skipVid, F&& f);
	void Move(LPCHARACTER v, int32_t x, int32_t y);
	void Fx(LPCHARACTER ch, Rune::Action action, uint8_t slot, uint32_t vid, int32_t x, int32_t y, uint16_t radius);
	void SendState(Player& p, uint32_t now, bool force = false);
	void Flush(Player& p);

	std::unordered_map<uint32_t, Player> m_players;  // PID
	std::unordered_map<uint32_t, Shield> m_shields;  // PID of the shielded player
	std::vector<Pending> m_pending;
	int m_guard = 0;
};
#endif
