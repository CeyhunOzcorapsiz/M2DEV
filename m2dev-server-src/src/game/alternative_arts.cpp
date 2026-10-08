#include "stdafx.h"
#include "alternative_arts.h"
#include "char.h"
#include "char_manager.h"
#include "sectree_manager.h"

extern int test_server;
#include "battle.h"
#include "affect.h"

#include "packet_structs.h"
#include "utils.h"
#include "../common/arts_rules.h"
#include <cmath>
#include <limits>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

CAlternativeArtsManager::CAlternativeArtsManager()
{
}

CAlternativeArtsManager::~CAlternativeArtsManager()
{
	m_player_states.clear();
}

void CAlternativeArtsManager::InitializeCharacter(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	uint32_t pid = ch->GetPlayerID();
	TAlternativeArtState state = {};
	state.flicker_charges = 6;
	state.flicker_max_charges = 6;
	state.shadow_momentum_stacks = 0;
	state.shadow_momentum_expire = 0;
	state.cyclone_active = false;
	state.frenzy_charges = 0;
	state.last_cyclone_pulse = 0;
	state.last_abyssal_pulse = 0;
	state.last_flicker_regen = get_dword_time();

	m_player_states[pid] = state;
	SendHudUpdate(ch);
}

void CAlternativeArtsManager::RemoveCharacter(LPCHARACTER ch)
{
	if (!ch)
		return;

	m_player_states.erase(ch->GetPlayerID());
}

uint8_t CAlternativeArtsManager::GetFlickerCharges(LPCHARACTER ch)
{
	if (!ch)
		return 0;
	auto it = m_player_states.find(ch->GetPlayerID());
	return (it != m_player_states.end()) ? it->second.flicker_charges : 6;
}

void CAlternativeArtsManager::SetFlickerCharges(LPCHARACTER ch, uint8_t charges)
{
	if (!ch)
		return;
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it != m_player_states.end())
	{
		it->second.flicker_charges = MIN(it->second.flicker_max_charges, charges);
		SendHudUpdate(ch);
	}
}

void CAlternativeArtsManager::AddFlickerCharge(LPCHARACTER ch, uint8_t amount)
{
	if (!ch)
		return;
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it != m_player_states.end())
	{
		it->second.flicker_charges = MIN(it->second.flicker_max_charges, it->second.flicker_charges + amount);
		SendHudUpdate(ch);
	}
}

bool CAlternativeArtsManager::ConsumeFlickerCharge(LPCHARACTER ch)
{
	if (!ch)
		return false;
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it == m_player_states.end())
		return false;

	if (it->second.flicker_charges > 0)
	{
		it->second.flicker_charges--;
		SendHudUpdate(ch);
		return true;
	}
	return false;
}

uint8_t CAlternativeArtsManager::GetShadowMomentum(LPCHARACTER ch)
{
	if (!ch)
		return 0;
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it == m_player_states.end())
		return 0;

	if (it->second.shadow_momentum_stacks > 0 &&
		arts_rules::MomentumRemaining(get_dword_time(), it->second.shadow_momentum_expire) == 0)
	{
		ResetShadowMomentum(ch);
		return 0;
	}

	return MIN(arts_rules::MomentumCap, it->second.shadow_momentum_stacks);
}

void CAlternativeArtsManager::AddShadowMomentum(LPCHARACTER ch)
{
	if (!ch)
		return;
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it == m_player_states.end())
		return;

	it->second.shadow_momentum_stacks = MIN(5, it->second.shadow_momentum_stacks + 1);
	it->second.shadow_momentum_expire = get_dword_time() + arts_rules::MomentumDuration;

	ch->AddAffect(AFFECT_SHADOW_MOMENTUM, POINT_NONE, it->second.shadow_momentum_stacks, 0, 7, 0, false);
	SendHudUpdate(ch);
}

void CAlternativeArtsManager::ResetShadowMomentum(LPCHARACTER ch)
{
	if (!ch)
		return;
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it == m_player_states.end())
		return;

	it->second.shadow_momentum_stacks = 0;
	it->second.shadow_momentum_expire = 0;
	ch->RemoveAffect(AFFECT_SHADOW_MOMENTUM);
	SendHudUpdate(ch);
}

bool CAlternativeArtsManager::IsCycloneActive(LPCHARACTER ch)
{
	if (!ch)
		return false;
	auto it = m_player_states.find(ch->GetPlayerID());
	return (it != m_player_states.end()) ? it->second.cyclone_active : false;
}

void CAlternativeArtsManager::SetCycloneActive(LPCHARACTER ch, bool active)
{
	if (!ch)
		return;
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it != m_player_states.end())
	{
		it->second.cyclone_active = active;
		if (active)
		{
			ch->AddAffect(AFFECT_CYCLONE_MODE, POINT_MOV_SPEED, 20, 0, 3600, 0, false);
			ch->ChatPacket(CHAT_TYPE_COMMAND, "art_hud cyclone 1");
		}
		else
		{
			ch->RemoveAffect(AFFECT_CYCLONE_MODE);
			it->second.frenzy_charges = 0;
			ch->ChatPacket(CHAT_TYPE_COMMAND, "art_hud cyclone 0");
		}
	}
}

void CAlternativeArtsManager::SendHudUpdate(LPCHARACTER ch)
{
	if (!ch || !ch->GetDesc())
		return;

	auto it = m_player_states.find(ch->GetPlayerID());
	if (it == m_player_states.end())
		return;

	uint32_t now = get_dword_time();
	uint32_t timeLeft = it->second.shadow_momentum_stacks > 0 ?
		arts_rules::MomentumRemaining(now, it->second.shadow_momentum_expire) : 0;

	ch->ChatPacket(CHAT_TYPE_COMMAND, "art_hud momentum %u %u %u",
		it->second.shadow_momentum_stacks,
		timeLeft,
		it->second.flicker_charges);
}

bool CAlternativeArtsManager::IsArtSkill(LPCHARACTER ch, uint32_t skill) const
{
	if (!ch || !ch->IsPC())
		return false;
	return (ch->GetJob() == JOB_ASSASSIN && (skill == 32 || skill == 33)) ||
		(ch->GetJob() == JOB_WARRIOR && (skill == 2 || skill == 18)) ||
		(ch->GetJob() == JOB_SURA && skill == 61) ||
		(ch->GetJob() == JOB_SHAMAN && (skill == 93 || skill == 106));
}

bool CAlternativeArtsManager::ValidateSkillUse(LPCHARACTER ch, uint32_t skill, LPCHARACTER victim, uint32_t targetRange)
{
	if (!IsArtSkill(ch, skill))
		return true;
	if (m_player_states.find(ch->GetPlayerID()) == m_player_states.end())
		return false;
	if (skill == 2)
		return true;
	if (!victim || victim == ch || victim->GetMapIndex() != ch->GetMapIndex() ||
		!ch->GetSectree() || !victim->GetSectree() || !battle_is_attackable(ch, victim))
		return false;
	const double distance = std::hypot(static_cast<double>(ch->GetX()) - victim->GetX(),
		static_cast<double>(ch->GetY()) - victim->GetY());
	if (skill == 32 || skill == 33)
	{
		if (GetFlickerCharges(ch) == 0 || distance > 2000.0)
			return false;
		int x, y;
		return GetFlickerLanding(ch, victim, x, y);
	}
	return targetRange == 0 || distance < static_cast<double>(targetRange) + 50.0;
}

bool CAlternativeArtsManager::GetFlickerLanding(LPCHARACTER ch, LPCHARACTER victim, int& x, int& y) const
{
	const double rotation = victim->GetRotation() * M_PI / 180.0;
	if (!std::isfinite(rotation))
		return false;
	const double landingX = static_cast<double>(victim->GetX()) - static_cast<int>(std::cos(rotation) * 120.0);
	const double landingY = static_cast<double>(victim->GetY()) - static_cast<int>(std::sin(rotation) * 120.0);
	if (landingX < (std::numeric_limits<int>::min)() || landingX > (std::numeric_limits<int>::max)() ||
		landingY < (std::numeric_limits<int>::min)() || landingY > (std::numeric_limits<int>::max)())
		return false;
	x = static_cast<int>(landingX);
	y = static_cast<int>(landingY);
	return SECTREE_MANAGER::instance().IsMovablePosition(ch->GetMapIndex(), x, y);
}

bool CAlternativeArtsManager::OnSkillUse(LPCHARACTER ch, uint32_t dwSkillVnum, LPCHARACTER pkVictim)
{
	if (!ch || !ch->IsPC())
		return false;

	// 1. Ninja Flicker Strike (Bıçak Çevirme 33 or Hızlı Saldırı 32)
	if (dwSkillVnum == 33 || dwSkillVnum == 32)
	{
		if (ch->GetJob() == JOB_ASSASSIN && pkVictim && pkVictim != ch)
		{
			return ProcessFlickerStrike(ch, pkVictim);
		}
	}

	// 2. Warrior Cyclone Mode Toggle (Kılıç Çevirme 2)
	if (dwSkillVnum == 2 && ch->GetJob() == JOB_WARRIOR)
	{
		bool current = IsCycloneActive(ch);
		SetCycloneActive(ch, !current);
		ch->ChatPacket(CHAT_TYPE_INFO, !current ? "Cyclone Kasırga Modu Aktif!" : "Cyclone Modu Kapatıldı.");
		return true;
	}

	// 3. Mental Warrior Earthshaker (Şiddetli Vuruş 18)
	if (dwSkillVnum == 18 && ch->GetJob() == JOB_WARRIOR && pkVictim)
	{
		ProcessEarthshaker(ch, pkVictim);
	}

	// 4. Weapon Sura Void Blade (Parmak Darbesi 61)
	if (dwSkillVnum == 61 && ch->GetJob() == JOB_SURA && pkVictim)
	{
		ProcessVoidBlade(ch, pkVictim);
	}

	// 5. Dragon Shaman Solar Flare (Ejderha Kükremesi 93)
	if (dwSkillVnum == 93 && ch->GetJob() == JOB_SHAMAN && pkVictim)
	{
		ProcessSolarFlare(ch, pkVictim);
	}

	// 6. Healing Shaman Chain Lightning (Şimşek Atma 106)
	if (dwSkillVnum == 106 && ch->GetJob() == JOB_SHAMAN && pkVictim)
	{
		ProcessChainLightning(ch, pkVictim);
	}

	return false;
}

void CAlternativeArtsManager::OnAttackHit(LPCHARACTER ch, LPCHARACTER pkVictim, int& iDamage)
{
	if (!ch || !ch->IsPC() || !pkVictim)
		return;

	// Shadow Momentum (+13% damage per stack, up to +65%)
	uint8_t momentum = GetShadowMomentum(ch);
	if (momentum > 0)
	{
		iDamage = arts_rules::ScaleDamage(iDamage, 100 + momentum * 13);
	}

	// Warrior Frenzy charges (+5% damage per stack)
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it != m_player_states.end() && it->second.frenzy_charges > 0)
	{
		const uint8_t frenzy = MIN(5, it->second.frenzy_charges);
		iDamage = arts_rules::ScaleDamage(iDamage, 100 + frenzy * 5);
	}
}

bool CAlternativeArtsManager::ProcessFlickerStrike(LPCHARACTER ch, LPCHARACTER pkVictim)
{
	if (!ch || !pkVictim || pkVictim->IsDead())
		return false;

	// Check range (up to 2000 cm = 20 meters)
	const double distance = std::hypot(static_cast<double>(ch->GetX()) - pkVictim->GetX(),
		static_cast<double>(ch->GetY()) - pkVictim->GetY());
	if (distance > 2000.0f)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Hedef çok uzakta (Flicker Menzili: 20m)!");
		return false;
	}

	int targetX, targetY;
	if (!GetFlickerLanding(ch, pkVictim, targetX, targetY))
		return false;
	if (!ConsumeFlickerCharge(ch))
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Yeterli Flicker Şarjı kalmadı!");
		return false;
	}

	// Teleport / Reposition character
	if (!ch->Show(ch->GetMapIndex(), targetX, targetY, pkVictim->GetZ()))
	{
		AddFlickerCharge(ch, 1);
		return false;
	}

	// Attack impact
	// CHARACTER::Damage applies Momentum through OnAttackHit exactly once.
	int totalDamage = arts_rules::ScaleDamage(ch->GetPoint(POINT_ATT_GRADE), 3, 1);

	// Deliver direct critical damage
	pkVictim->Damage(ch, totalDamage, DAMAGE_TYPE_NORMAL);

	// 50% chance to restore charge on hit!
	if (number(1, 100) <= 50)
	{
		AddFlickerCharge(ch, 1);
	}

	// Add Shadow Momentum stack (up to 5)
	AddShadowMomentum(ch);

	// Visual effect command for purple trail
	ch->ChatPacket(CHAT_TYPE_COMMAND, "art_vfx flicker %d %d %d", pkVictim->GetVID(), targetX, targetY);

	return true;
}

struct FVacuumAndDamage
{
	LPCHARACTER m_ch;
	int m_damage;

	FVacuumAndDamage(LPCHARACTER ch, int damage) : m_ch(ch), m_damage(damage) {}

	void operator()(LPENTITY ent)
	{
		if (!ent || !ent->IsType(ENTITY_CHARACTER))
			return;

		LPCHARACTER victim = reinterpret_cast<LPCHARACTER>(ent);
		if (!victim || victim == m_ch || victim->IsDead() || victim->IsPC())
			return;

		float dist = DISTANCE_SQRT(m_ch->GetX() - victim->GetX(), m_ch->GetY() - victim->GetY());
		if (dist <= 600.0f)
		{
			// Vacuum pull: shift monster 120 units towards the player
			float dx = m_ch->GetX() - victim->GetX();
			float dy = m_ch->GetY() - victim->GetY();
			float len = sqrt(dx * dx + dy * dy);
			if (len > 10.0f)
			{
				int pullX = victim->GetX() + static_cast<int>((dx / len) * 120.0f);
				int pullY = victim->GetY() + static_cast<int>((dy / len) * 120.0f);
				victim->Show(victim->GetMapIndex(), pullX, pullY, victim->GetZ());
			}

			// Deal vacuum pulse damage
			victim->Damage(m_ch, m_damage, DAMAGE_TYPE_NORMAL);
		}
	}
};

void CAlternativeArtsManager::ProcessCyclonePulse(LPCHARACTER ch)
{
	if (!ch || ch->IsDead() || !ch->GetSectree())
		return;

	int pulseDamage = arts_rules::ScaleDamage(ch->GetPoint(POINT_ATT_GRADE), 60);
	FVacuumAndDamage f(ch, pulseDamage);
	ch->GetSectree()->ForEachAround(f);

	// Increment Frenzy stacks
	auto it = m_player_states.find(ch->GetPlayerID());
	if (it != m_player_states.end())
	{
		it->second.frenzy_charges = MIN(5, it->second.frenzy_charges + 1);
		ch->AddAffect(AFFECT_FRENZY_CHARGE, POINT_ATT_SPEED, it->second.frenzy_charges * 5, 0, 5, 0, false);
	}
}

void CAlternativeArtsManager::ProcessEarthshaker(LPCHARACTER ch, LPCHARACTER pkVictim)
{
	if (!ch || !pkVictim || !ch->GetSectree())
		return;

	int shockDamage = arts_rules::ScaleDamage(ch->GetPoint(POINT_ATT_GRADE), 150);
	FVacuumAndDamage f(ch, shockDamage);
	ch->GetSectree()->ForEachAround(f);

	pkVictim->AddAffect(AFFECT_STUN, POINT_NONE, 0, AFF_STUN, 1, 0, false);
	ch->ChatPacket(CHAT_TYPE_COMMAND, "art_vfx earthshaker %d %d", pkVictim->GetX(), pkVictim->GetY());
}

void CAlternativeArtsManager::ProcessVoidBlade(LPCHARACTER ch, LPCHARACTER pkVictim)
{
	if (!ch || !pkVictim)
		return;

	int echoDamage = arts_rules::ScaleDamage(ch->GetPoint(POINT_MAGIC_ATT_GRADE), 180);
	pkVictim->Damage(ch, echoDamage, DAMAGE_TYPE_MAGIC);

	ch->ChatPacket(CHAT_TYPE_COMMAND, "art_vfx voidblade %d %d", pkVictim->GetX(), pkVictim->GetY());
}

void CAlternativeArtsManager::ProcessAbyssalNovaPulse(LPCHARACTER ch)
{
	if (!ch || !ch->GetSectree())
		return;

	int darkDamage = arts_rules::ScaleDamage(ch->GetPoint(POINT_MAGIC_ATT_GRADE), 50);
	FVacuumAndDamage f(ch, darkDamage);
	ch->GetSectree()->ForEachAround(f);
}

void CAlternativeArtsManager::ProcessSolarFlare(LPCHARACTER ch, LPCHARACTER pkVictim)
{
	if (!ch || !pkVictim || !ch->GetSectree())
		return;

	int meteorDamage = arts_rules::ScaleDamage(ch->GetPoint(POINT_MAGIC_ATT_GRADE), 220);
	FVacuumAndDamage f(ch, meteorDamage);
	ch->GetSectree()->ForEachAround(f);

	ch->ChatPacket(CHAT_TYPE_COMMAND, "art_vfx solarflare %d %d", pkVictim->GetX(), pkVictim->GetY());
}

struct FChainLightning
{
	LPCHARACTER m_ch;
	LPCHARACTER m_primary;
	int m_damage;
	int m_count;

	FChainLightning(LPCHARACTER ch, LPCHARACTER primary, int damage)
		: m_ch(ch), m_primary(primary), m_damage(damage), m_count(0) {}

	void operator()(LPENTITY ent)
	{
		if (m_count >= 8)
			return;

		if (!ent || !ent->IsType(ENTITY_CHARACTER))
			return;

		LPCHARACTER victim = reinterpret_cast<LPCHARACTER>(ent);
		if (!victim || victim == m_ch || victim == m_primary || victim->IsDead() || victim->IsPC())
			return;

		float dist = DISTANCE_SQRT(m_primary->GetX() - victim->GetX(), m_primary->GetY() - victim->GetY());
		if (dist <= 1000.0f)
		{
			victim->Damage(m_ch, m_damage, DAMAGE_TYPE_ELEC);
			m_ch->ChatPacket(CHAT_TYPE_COMMAND, "art_vfx chain %d %d", m_primary->GetVID(), victim->GetVID());
			m_count++;
		}
	}
};

void CAlternativeArtsManager::ProcessChainLightning(LPCHARACTER ch, LPCHARACTER pkVictim)
{
	if (!ch || !pkVictim || !ch->GetSectree())
		return;

	int chainDamage = arts_rules::ScaleDamage(ch->GetPoint(POINT_MAGIC_ATT_GRADE), 140);
	pkVictim->Damage(ch, chainDamage, DAMAGE_TYPE_ELEC);

	FChainLightning f(ch, pkVictim, chainDamage);
	ch->GetSectree()->ForEachAround(f);
}

void CAlternativeArtsManager::OnHeartbeatPulse(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	auto it = m_player_states.find(ch->GetPlayerID());
	if (it == m_player_states.end())
		return;

	uint32_t now = get_dword_time();

	// Check Shadow Momentum expiration
	if (it->second.shadow_momentum_stacks > 0 &&
		arts_rules::MomentumRemaining(now, it->second.shadow_momentum_expire) == 0)
	{
		ResetShadowMomentum(ch);
	}

	// Cyclone continuous spin ticks every 500ms
	if (it->second.cyclone_active)
	{
		if (now - it->second.last_cyclone_pulse >= 500)
		{
			it->second.last_cyclone_pulse = now;
			ProcessCyclonePulse(ch);
		}
	}

	// Sura Abyssal Nova tick if Dark Protection is active
	if (ch->GetJob() == JOB_SURA && ch->IsAffectFlag(AFF_JUMAGAP))
	{
		if (now - it->second.last_abyssal_pulse >= 1500)
		{
			it->second.last_abyssal_pulse = now;
			ProcessAbyssalNovaPulse(ch);
		}
	}

	// Regenerate 1 Flicker charge every 4 seconds
	if (now - it->second.last_flicker_regen >= 4000)
	{
		it->second.last_flicker_regen = now;
		if (it->second.flicker_charges < it->second.flicker_max_charges)
		{
			AddFlickerCharge(ch, 1);
		}
	}
}
