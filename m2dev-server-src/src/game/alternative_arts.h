#pragma once

#include "stdafx.h"
#include <cstdint>
#include <string>
#include <unordered_map>
#include <vector>

class CHARACTER;
typedef CHARACTER* LPCHARACTER;

enum EAlternativeArtType
{
	ART_NONE = 0,
	ART_FLICKER_STRIKE = 1,       // Ninja Blade: Teleport slashes, Charges, Shadow Momentum
	ART_CYCLONE = 2,              // Warrior Body: Moving vortex sword spin, vacuum pull
	ART_EARTHSHAKER = 3,          // Warrior Mental: Shockwave cascades, seismic fissure
	ART_VOID_BLADE = 4,           // Sura Weapon: Dimensional rift collapse, echo detonation
	ART_ABYSSAL_NOVA = 5,         // Sura Black Magic: Continuous dark void aura pulses
	ART_SOLAR_FLARE = 6,          // Shaman Dragon: Sky meteor rain on Dragon Roar
	ART_CHAIN_LIGHTNING = 7,      // Shaman Healing: Multi-target cascading electric arcs
	ART_MASTER_OF_CHAINS = 8,     // Ninja Archer: Multi-ricochet piercing arrows
	ART_MAX_NUM
};

struct TAlternativeArtState
{
	uint8_t  flicker_charges;         // Current charges (0-6)
	uint8_t  flicker_max_charges;     // Max charges (default 6)
	uint8_t  shadow_momentum_stacks;  // Current momentum stacks (0-5)
	uint32_t shadow_momentum_expire;  // Timestamp in ms when momentum expires
	bool     cyclone_active;          // Whether cyclone spin is toggled on
	uint8_t  frenzy_charges;          // Current warrior frenzy charges (0-5)
	uint32_t last_cyclone_pulse;      // Last vacuum & damage tick time
	uint32_t last_abyssal_pulse;      // Last dark aura tick time
	uint32_t last_flicker_regen;      // Per-character charge clock, including wraparound
};

class CAlternativeArtsManager : public singleton<CAlternativeArtsManager>
{
public:
	CAlternativeArtsManager();
	virtual ~CAlternativeArtsManager();

	void InitializeCharacter(LPCHARACTER ch);
	void RemoveCharacter(LPCHARACTER ch);

	// Core Alternative Arts processing
	bool IsArtSkill(LPCHARACTER ch, uint32_t skill) const;
	bool ValidateSkillUse(LPCHARACTER ch, uint32_t skill, LPCHARACTER victim, uint32_t targetRange);
	bool GetFlickerLanding(LPCHARACTER ch, LPCHARACTER victim, int& x, int& y) const;
	bool OnSkillUse(LPCHARACTER ch, uint32_t dwSkillVnum, LPCHARACTER pkVictim);
	void OnAttackHit(LPCHARACTER ch, LPCHARACTER pkVictim, int& iDamage);
	void OnHeartbeatPulse(LPCHARACTER ch);

	// Class-specific abilities
	bool ProcessFlickerStrike(LPCHARACTER ch, LPCHARACTER pkVictim);
	void ProcessCyclonePulse(LPCHARACTER ch);
	void ProcessEarthshaker(LPCHARACTER ch, LPCHARACTER pkVictim);
	void ProcessVoidBlade(LPCHARACTER ch, LPCHARACTER pkVictim);
	void ProcessAbyssalNovaPulse(LPCHARACTER ch);
	void ProcessSolarFlare(LPCHARACTER ch, LPCHARACTER pkVictim);
	void ProcessChainLightning(LPCHARACTER ch, LPCHARACTER pkVictim);

	// Momentum & Charges API
	uint8_t  GetFlickerCharges(LPCHARACTER ch);
	void     SetFlickerCharges(LPCHARACTER ch, uint8_t charges);
	void     AddFlickerCharge(LPCHARACTER ch, uint8_t amount = 1);
	bool     ConsumeFlickerCharge(LPCHARACTER ch);

	uint8_t  GetShadowMomentum(LPCHARACTER ch);
	void     AddShadowMomentum(LPCHARACTER ch);
	void     ResetShadowMomentum(LPCHARACTER ch);

	bool     IsCycloneActive(LPCHARACTER ch);
	void     SetCycloneActive(LPCHARACTER ch, bool active);

	void     SendHudUpdate(LPCHARACTER ch);

private:
	std::unordered_map<uint32_t, TAlternativeArtState> m_player_states;
};
