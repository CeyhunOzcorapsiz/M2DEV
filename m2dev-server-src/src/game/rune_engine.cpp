#include "stdafx.h"
#ifdef ENABLE_RUNE_CIRCLE
#include "rune_engine.h"
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "item.h"
#include "affect.h"
#include "utils.h"
extern int test_server;
#include "battle.h"
#include "party.h"
#include "sectree.h"
#include "sectree_manager.h"
#include "common/emblem_rules.h"
#include <algorithm>
#include <cmath>

using namespace Rune;

namespace {
bool Expired(uint32_t now, uint32_t deadline) { return int32_t(now - deadline) >= 0; }
bool Boss(LPCHARACTER v) { return v->GetMobRank() >= MOB_RANK_BOSS || v->IsStone(); }
int Seconds(int32_t ms) { return std::max(1, int((ms + 999) / 1000)); }
int32_t Scale(int32_t value, int32_t bps) { return int32_t(std::min<int64_t>(INT32_MAX, std::max<int64_t>(0, int64_t(value) * bps / 10000))); }
int64_t Dist2(int32_t ax, int32_t ay, int32_t bx, int32_t by) { const int64_t dx = int64_t(ax) - bx, dy = int64_t(ay) - by; return dx * dx + dy * dy; }
LPCHARACTER Victim(uint32_t vid, LPCHARACTER ch)
{
	LPCHARACTER v = vid ? CHARACTER_MANAGER::instance().Find(vid) : nullptr;
	if (!v || v->IsDead() || v->IsPC() || v->GetMapIndex() != ch->GetMapIndex())
		return nullptr;
	return v;
}
// Crowd control never reaches bosses or stones and respects immunity flags (same rule as the seal engine).
void Slow(LPCHARACTER v, int seconds, int pct)
{
	if (!v || v->IsDead() || Boss(v) || v->IsImmune(IMMUNE_SLOW) || v->IsAffectFlag(AFF_SLOW))
		return;
	v->AddAffect(AFFECT_SLOW, POINT_MOV_SPEED, -std::clamp(pct, 1, 60), AFF_SLOW, seconds, 0, true);
}
void Stun(LPCHARACTER v, int seconds)
{
	if (!v || v->IsDead() || Boss(v) || v->IsImmune(IMMUNE_STUN) || v->IsAffectFlag(AFF_STUN))
		return;
	v->AddAffect(AFFECT_STUN, POINT_NONE, 0, AFF_STUN, seconds, 0, true);
}
// Skill index of the character's subclass (0..5) or -1.
int SkillIndex(LPCHARACTER ch, uint32_t skill)
{
	const int job = ch->GetJob(), group = ch->GetSkillGroup();
	if (job < 0 || job > 3 || group < 1 || group > 2)
		return -1;
	const auto& s = Emblem::Skills[job][group - 1];
	for (int i = 0; i < 6; ++i)
		if (s.skills[i] && s.skills[i] == skill)
			return i;
	return -1;
}
}

// ---------------------------------------------------------------------------------------
CRuneEngine::Player* CRuneEngine::Get(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return nullptr;
	auto it = m_players.find(ch->GetPlayerID());
	if (it == m_players.end())
	{
		Player& p = m_players[ch->GetPlayerID()];
		p.ch = ch;
		Build(p);
		return &p;
	}
	it->second.ch = ch;
	return &it->second;
}

void CRuneEngine::Build(Player& p)
{
	LPCHARACTER ch = p.ch;
	for (uint8_t i = 0; i < SlotCount; ++i)
	{
		Slot& slot = p.circle.slot[i];
		LPITEM item = ch->GetWear(WEAR_MAX_NUM + CircleWearOffset + i);
		const Def* d = item && item->IsSeal() && item->GetSubType() == SEAL_RUNE ? FromVnum(item->GetVnum()) : nullptr;
		const uint16_t rune = d && !d->skillRune ? d->id : 0;
		if (rune != slot.rune || (item ? item->GetID() : 0) != p.itemId[i])
			slot = Slot{};                       // another rune: counters and cooldown start fresh
		slot.rune = rune;
		slot.xp = rune ? uint32_t(std::clamp<long>(item->GetSocket(0), 0, long(MaxXp))) : 0;
		p.itemId[i] = rune ? item->GetID() : 0;

		LPITEM skillItem = ch->GetWear(WEAR_MAX_NUM + SkillWearOffset + i);
		const Def* s = skillItem && skillItem->IsSeal() && skillItem->GetSubType() == SEAL_SKILL_RUNE ? FromVnum(skillItem->GetVnum()) : nullptr;
		p.skillRune[i] = s && s->skillRune ? s->id : 0;
	}
	p.stateDirty = true;
	SendState(p, get_dword_time(), true);
}

void CRuneEngine::Flush(Player& p)
{
	if (!p.dirty || !p.ch)
		return;
	p.dirty = false;
	for (uint8_t i = 0; i < SlotCount; ++i)
	{
		LPITEM item = p.itemId[i] ? p.ch->GetWear(WEAR_MAX_NUM + CircleWearOffset + i) : nullptr;
		if (!item || item->GetID() != p.itemId[i])
			continue;
		const uint32_t xp = p.circle.slot[i].xp;
		if (uint32_t(item->GetSocket(0)) != xp)
			item->SetSocket(0, xp);
		if (xp && !item->GetSocket(1))
			item->SetSocket(1, 1);                 // K21: labour binds — a rune that has fired is bound
	}
}

void CRuneEngine::Refresh(LPCHARACTER ch)
{
	if (Player* p = Get(ch))
	{
		Flush(*p);
		Build(*p);
	}
}

void CRuneEngine::Remove(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;
	auto it = m_players.find(ch->GetPlayerID());
	if (it != m_players.end())
	{
		Flush(it->second);
		m_players.erase(it);
	}
	m_shields.erase(ch->GetPlayerID());
}

void CRuneEngine::Clear(LPCHARACTER ch)
{
	auto it = ch ? m_players.find(ch->GetPlayerID()) : m_players.end();
	if (it == m_players.end())
		return;
	Player& p = it->second;
	Flush(p);
	p.burns.clear(); p.delayed.clear(); p.orbs.clear(); p.rings.clear(); p.exposed.clear();
	for (auto& s : p.circle.slot)
		s.counter = 0;
	m_shields.erase(ch->GetPlayerID());
	p.stateDirty = true;
}

// ---------------------------------------------------------------------------------------
int CRuneEngine::Base(LPCHARACTER ch) const
{
	return std::max(ch->GetPoint(POINT_ATT_GRADE), ch->GetPoint(POINT_MAGIC_ATT_GRADE));
}

bool CRuneEngine::Hit(LPCHARACTER ch, LPCHARACTER victim, int dam)
{
	if (!ch || !victim || victim == ch || victim->IsPC() || victim->IsDead() || dam <= 0 || !battle_is_attackable(ch, victim))
		return false;
	++m_guard;
	victim->Damage(ch, dam, DAMAGE_TYPE_MELEE);
	--m_guard;
	return true;
}

template <class F>
void CRuneEngine::ForTargets(LPCHARACTER ch, int32_t x, int32_t y, int radius, int cap, uint32_t skipVid, F&& f)
{
	if (!ch->GetSectree() || cap <= 0 || radius <= 0)
		return;
	struct Collect
	{
		LPCHARACTER ch; int32_t x, y; int64_t r2; uint32_t skip; std::vector<std::pair<int64_t, uint32_t>> found;
		void operator()(LPENTITY ent)
		{
			if (!ent->IsType(ENTITY_CHARACTER))
				return;
			LPCHARACTER v = static_cast<LPCHARACTER>(ent);
			if (v == ch || v->IsPC() || v->IsDead() || v->GetVID() == skip || !battle_is_attackable(ch, v))
				return;
			const int64_t d2 = Dist2(v->GetX(), v->GetY(), x, y);
			if (d2 <= r2)
				found.emplace_back(d2, v->GetVID());
		}
	} c{ch, x, y, int64_t(radius) * radius, skipVid, {}};
	ch->GetSectree()->ForEachAround(c);
	std::sort(c.found.begin(), c.found.end());
	int n = 0;
	for (const auto& entry : c.found)            // resolved again by VID: a hit may kill an earlier one
	{
		if (n >= cap)
			break;
		if (LPCHARACTER v = Victim(entry.second, ch))
		{
			f(v);
			++n;
		}
	}
}

void CRuneEngine::Move(LPCHARACTER v, int32_t x, int32_t y)
{
	if (!v || v->IsDead() || Boss(v) || IS_SET(v->GetAIFlag(), AIFLAG_NOMOVE))
		return;
	if (!SECTREE_MANAGER::instance().IsMovablePosition(v->GetMapIndex(), x, y))
		return;
	v->Sync(x, y);
	v->Goto(x, y);
	v->CalculateMoveDuration();
	v->SyncPacket();
}

void CRuneEngine::Fx(LPCHARACTER ch, Action action, uint8_t slot, uint32_t vid, int32_t x, int32_t y, uint16_t radius)
{
	Rune::Fx fx{};
	fx.action = uint8_t(action); fx.slot = slot; fx.vid = vid; fx.x = x; fx.y = y; fx.radius = radius;
	ch->PacketAround(&fx, sizeof(fx));
}

void CRuneEngine::SendState(Player& p, uint32_t now, bool force)
{
	LPCHARACTER ch = p.ch;
	if (!ch || !ch->GetDesc() || (!force && (!p.stateDirty || !Expired(now, p.stateAt + 250))))
		return;
	State st{};
	for (uint8_t i = 0; i < SlotCount; ++i)
	{
		const Slot& s = p.circle.slot[i];
		st.slot[i].rune = s.rune;
		st.slot[i].level = s.rune ? s.Level() : 0;
		st.slot[i].counter = s.counter;
		st.slot[i].cooldown = uint16_t(std::min<uint32_t>(65535, Expired(now, s.readyAt) ? 0 : s.readyAt - now));
		st.slot[SlotCount + i].rune = p.skillRune[i];
	}
	ch->GetDesc()->Packet(&st, sizeof(st));
	p.stateDirty = false;
	p.stateAt = now;
}

// ---------------------------------------------------------------------------------------
void CRuneEngine::Dispatch(Player& p, Trigger t, LPCHARACTER victim)
{
	if (m_guard || p.circle.Empty() || p.ch->IsDead())
		return;
	const uint32_t now = get_dword_time();
	Fires fires;
	Rune::Dispatch(p.circle, t, now, fires);
	// Executing a fire may emit conditional signals that append further fires to the same set.
	for (uint8_t i = 0; i < fires.n; ++i)
		Execute(p, fires.f[i], victim, fires, now);
	if (fires.n)
	{
		p.dirty = true;
		p.stateDirty = true;
	}
}

void CRuneEngine::Execute(Player& p, const Fire& f, LPCHARACTER victim, Fires& chain, uint32_t now)
{
	const uint8_t before = LevelOf(p.circle.slot[f.slot].xp - 1);
	Apply(p, f.slot, f.depth, f.def->effect, victim, chain, now);
	if (f.awakened)
		Apply(p, f.slot, f.depth, f.def->awaken, victim, chain, now);
	if (LevelOf(p.circle.slot[f.slot].xp) != before)
	{
		p.dirty = true;
		Flush(p);                                // a level-up is saved at once
	}
}

void CRuneEngine::Apply(Player& p, uint8_t slot, uint8_t depth, const Effect& e, LPCHARACTER victim, Fires& chain, uint32_t now)
{
	LPCHARACTER ch = p.ch;
	const int base = Base(ch);
	if (victim && (victim->IsDead() || victim->GetMapIndex() != ch->GetMapIndex()))
		victim = nullptr;
	if (!victim)
		victim = Victim(p.lastVictim, ch);
	const Def* def = Find(p.circle.slot[slot].rune);
	switch (e.action)
	{
		case Action::Burn:
			if (victim)
			{
				const int32_t duration = e.p[P::burn_duration];
				Burn b; b.vid = victim->GetVID(); b.until = now + duration; b.next = now + 1000;
				b.tick = std::max(1, Scale(base, e.p[P::burn_coef]) / std::max(1, int(duration / 1000)));
				p.burns.push_back(b);
				Fx(ch, e.action, slot, b.vid, victim->GetX(), victim->GetY(), 0);
			}
			break;
		case Action::BurnSpread:
			if (victim)
				for (auto& b : p.burns)
					if (b.vid == victim->GetVID())
						b.spread = uint16_t(e.p[P::burn_spread_radius]);
			break;
		case Action::Chain:
		case Action::ChainSparkReturn:
		{
			if (e.action == Action::ChainSparkReturn)
				break;                               // handled with the chain it belongs to (below)
			if (!victim)
				break;
			int hits = 0;
			const uint32_t origin = victim->GetVID();
			ForTargets(ch, victim->GetX(), victim->GetY(), e.p[P::chain_range], e.p[P::chain_targets], origin, [&](LPCHARACTER v) {
				if (Hit(ch, v, Scale(base, e.p[P::chain_coef])))
				{
					++hits;
					Fx(ch, e.action, slot, v->GetVID(), v->GetX(), v->GetY(), 0);
				}
			});
			// Awakened: every bounce gives a spark back, up to the awakening's cap.
			if (def && def->awaken.action == Action::ChainSparkReturn && LevelOf(p.circle.slot[slot].xp) >= MaxLevel)
				for (int k = 0; k < std::min<int>(hits, def->awaken.p[P::chain_spark_return_max]); ++k)
					Rune::Emit(p.circle, slot, Signal::Spark, depth, now, chain);
			break;
		}
		case Action::Repeat:
			if (victim)
			{
				Delayed d; d.at = now + e.p[P::repeat_delay]; d.vid = victim->GetVID(); d.dam = Scale(base, e.p[P::repeat_coef]);
				p.delayed.push_back(d);
			}
			break;
		case Action::RepeatSecondTarget:
			if (!p.delayed.empty())
				p.delayed.back().second = uint16_t(e.p[P::repeat_second_target_range]);
			break;
		case Action::Orb:
			if (p.eventPos || victim)
			{
				Orb o; o.x = p.eventPos ? p.eventX : victim->GetX(); o.y = p.eventPos ? p.eventY : victim->GetY();
				o.until = now + e.p[P::orb_duration]; o.sp = e.p[P::orb_sp];
				p.orbs.push_back(o);
				Fx(ch, e.action, slot, 0, o.x, o.y, 0);
			}
			break;
		case Action::OrbMagnet:
			p.pickRadius = uint16_t(std::max<int32_t>(150, e.p[P::orb_magnet_radius]));
			break;
		case Action::Burst:
		{
			const int32_t radius = e.p[P::burst_radius], push = e.p[P::burst_push];
			const int32_t cx = ch->GetX(), cy = ch->GetY();
			ForTargets(ch, cx, cy, radius, 12, 0, [&](LPCHARACTER v) {
				Hit(ch, v, Scale(base, e.p[P::burst_coef]));
				if (!v->IsDead() && push > 0)
				{
					const double dx = double(v->GetX()) - cx, dy = double(v->GetY()) - cy, len = std::max(1.0, std::sqrt(dx * dx + dy * dy));
					Move(v, int32_t(v->GetX() + dx / len * push), int32_t(v->GetY() + dy / len * push));
				}
			});
			Fx(ch, e.action, slot, 0, cx, cy, uint16_t(radius));
			break;
		}
		case Action::BurstStun:
		{
			const int32_t radius = def ? def->effect.p[P::burst_radius] + def->effect.p[P::burst_push] : 600;
			ForTargets(ch, ch->GetX(), ch->GetY(), radius, 12, 0, [&](LPCHARACTER v) { Stun(v, Seconds(e.p[P::burst_stun_duration])); });
			break;
		}
		case Action::Haste:
			ch->AddAffect(AFFECT_RUNE_HASTE, POINT_MOV_SPEED, std::clamp(e.p[P::haste_move] / 100, 1, 60), AFF_NONE, Seconds(e.p[P::haste_duration]), 0, true);
			Fx(ch, e.action, slot, ch->GetVID(), ch->GetX(), ch->GetY(), 0);
			break;
		case Action::MistCloud:
			// Mist around the player: a short dodge window while it lasts.
			ch->AddAffect(AFFECT_RUNE_MIST, POINT_DODGE, std::clamp(e.p[P::mist_cloud_dodge] / 100, 1, 50), AFF_NONE, Seconds(e.p[P::mist_cloud_duration]), 0, true);
			Fx(ch, e.action, slot, 0, ch->GetX(), ch->GetY(), uint16_t(e.p[P::mist_cloud_radius]));
			break;
		case Action::Dagger:
		{
			if (!victim)
				break;
			const bool jump = def && def->awaken.action == Action::DaggerJump && LevelOf(p.circle.slot[slot].xp) >= MaxLevel;
			LPCHARACTER target = victim;
			bool crit = false;
			for (int h = 0; h < std::clamp(e.p[P::dagger_hits], 1, 5); ++h)
			{
				if (!target || target->IsDead())
				{
					if (!jump)
						break;
					LPCHARACTER next = nullptr;
					ForTargets(ch, victim->GetX(), victim->GetY(), def->awaken.p[P::dagger_jump_range], 1, victim->GetVID(), [&](LPCHARACTER v) { next = v; });
					if (!(target = next))
						break;
				}
				crit |= number(1, 100) <= std::max(0, ch->GetPoint(POINT_CRITICAL_PCT));
				Fx(ch, e.action, slot, target->GetVID(), target->GetX(), target->GetY(), 0);
				Hit(ch, target, Scale(base, e.p[P::dagger_coef]));
			}
			if (crit && def && def->emitWhen == EmitWhen::Crit)
				Rune::Emit(p.circle, slot, def->emit, depth, now, chain);
			break;
		}
		case Action::DaggerJump:
		case Action::PullExpose:
		case Action::ShieldRetort:
			break;                                   // read by the main effect of the same rune
		case Action::Pull:
		{
			if (!victim)
				break;
			const int32_t tx = victim->GetX(), ty = victim->GetY(), keep = e.p[P::pull_radius];
			const bool expose = def && def->awaken.action == Action::PullExpose && LevelOf(p.circle.slot[slot].xp) >= MaxLevel;
			ForTargets(ch, tx, ty, e.p[P::pull_range], 8, victim->GetVID(), [&](LPCHARACTER v) {
				const double dx = double(v->GetX()) - tx, dy = double(v->GetY()) - ty, len = std::sqrt(dx * dx + dy * dy);
				if (len > keep)
					Move(v, int32_t(tx + dx / len * keep), int32_t(ty + dy / len * keep));
				if (expose)
				{
					p.exposed[v->GetVID()] = now + def->awaken.p[P::pull_expose_duration];
					p.exposedBps = uint16_t(def->awaken.p[P::pull_expose_taken]);
				}
			});
			Fx(ch, e.action, slot, victim->GetVID(), tx, ty, uint16_t(e.p[P::pull_range]));
			break;
		}
		case Action::Shield:
		{
			const bool retort = def && def->awaken.action == Action::ShieldRetort && LevelOf(p.circle.slot[slot].xp) >= MaxLevel;
			auto give = [&](LPCHARACTER m) {
				if (!m || m->IsDead() || m->GetMapIndex() != ch->GetMapIndex() || Dist2(m->GetX(), m->GetY(), ch->GetX(), ch->GetY()) > 1500LL * 1500LL)
					return;
				Shield& s = m_shields[m->GetPlayerID()];
				s.pool = int64_t(m->GetMaxHP()) * e.p[P::shield_max_hp] / 10000;
				s.until = now + e.p[P::shield_duration];
				s.owner = ch->GetPlayerID();
				s.retort = retort ? Scale(base, def->awaken.p[P::shield_retort_coef]) : 0;
				Fx(ch, e.action, slot, m->GetVID(), m->GetX(), m->GetY(), 0);
			};
			if (LPPARTY party = ch->GetParty())
				party->ForEachOnlineMember(give);
			else
				give(ch);
			break;
		}
		default:
			break;                                   // skill runes run in OnSkillCast
	}
}

// ---------------------------------------------------------------------------------------
void CRuneEngine::OnCrit(LPCHARACTER ch, LPCHARACTER victim)
{
	if (!m_guard && ch && victim && Get(ch))
		m_pending.push_back(Pending{ch->GetPlayerID(), victim->GetVID(), victim->GetX(), victim->GetY(), Trigger::Crit});
}

void CRuneEngine::OnKill(LPCHARACTER ch, LPCHARACTER victim)
{
	Player* p = Get(ch);
	if (!p || !victim || m_guard)
		return;
	uint8_t extra = 0;
	for (const auto& r : p->rings)               // Seal Ring: kills inside the ring count more than once
		if (!Expired(get_dword_time(), r.until) && Dist2(victim->GetX(), victim->GetY(), r.x, r.y) <= int64_t(r.radius) * r.radius)
			extra = std::max<uint8_t>(extra, uint8_t(r.essence > 0 ? r.essence - 1 : 0));
	for (uint8_t i = 0; i <= extra; ++i)
		m_pending.push_back(Pending{ch->GetPlayerID(), victim->GetVID(), victim->GetX(), victim->GetY(), Trigger::Kill});
}

void CRuneEngine::OnDodgeOrBlock(LPCHARACTER ch)
{
	if (!m_guard && ch && Get(ch))
		m_pending.push_back(Pending{ch->GetPlayerID(), 0, ch->GetX(), ch->GetY(), Trigger::DodgeOrBlock});
}

void CRuneEngine::OnStageCleared(LPCHARACTER ch)
{
	if (Player* p = Get(ch))
		Dispatch(*p, Trigger::StageClear, nullptr);
}

void CRuneEngine::OnSkillCast(LPCHARACTER ch, uint32_t skill, LPCHARACTER victim)
{
	Player* p = Get(ch);
	if (!p || m_guard)
		return;
	if (victim && !victim->IsPC())
		p->lastVictim = victim->GetVID();
	Dispatch(*p, Trigger::SkillCast, victim);
	const int index = SkillIndex(ch, skill);
	const Def* d = index >= 0 ? Find(p->skillRune[index]) : nullptr;
	if (!d || !victim || victim->IsPC() || victim->IsDead())
		return;
	const uint32_t now = get_dword_time();
	const int base = Base(ch);
	const Effect& e = d->effect;
	switch (e.action)
	{
		case Action::SplitHit:
			ForTargets(ch, victim->GetX(), victim->GetY(), 300, std::max(0, e.p[P::split_hit_targets] - 1), victim->GetVID(),
				[&](LPCHARACTER v) { Hit(ch, v, Scale(base, e.p[P::split_hit_coef])); Fx(ch, e.action, uint8_t(SlotCount + index), v->GetVID(), v->GetX(), v->GetY(), 0); });
			break;
		case Action::ChannelWave:
		{
			const double dx = double(victim->GetX()) - ch->GetX(), dy = double(victim->GetY()) - ch->GetY(), len = std::max(1.0, std::sqrt(dx * dx + dy * dy));
			const Emblem::Point a{double(ch->GetX()), double(ch->GetY())};
			const Emblem::Point b{a.x + dx / len * e.p[P::channel_wave_length], a.y + dy / len * e.p[P::channel_wave_length]};
			ForTargets(ch, ch->GetX(), ch->GetY(), e.p[P::channel_wave_length], 12, 0, [&](LPCHARACTER v) {
				if (Emblem::SegmentDist({double(v->GetX()), double(v->GetY())}, a, b) <= e.p[P::channel_wave_width])
					Hit(ch, v, Scale(base, e.p[P::channel_wave_coef]));
			});
			Fx(ch, e.action, uint8_t(SlotCount + index), 0, int32_t(b.x), int32_t(b.y), uint16_t(e.p[P::channel_wave_width]));
			break;
		}
		case Action::Ring:
		{
			Ring r; r.x = victim->GetX(); r.y = victim->GetY(); r.until = now + e.p[P::ring_duration]; r.next = now;
			r.radius = uint16_t(e.p[P::ring_radius]); r.slow = uint16_t(e.p[P::ring_slow]); r.essence = uint8_t(e.p[P::ring_essence]);
			p->rings.push_back(r);
			Fx(ch, e.action, uint8_t(SlotCount + index), 0, r.x, r.y, r.radius);
			break;
		}
		default:
			break;
	}
}

int CRuneEngine::OnDealDamage(LPCHARACTER ch, LPCHARACTER victim, int dam)
{
	Player* p = Get(ch);
	if (!p || !victim || dam <= 0)
		return dam;
	if (!m_guard)
		p->lastVictim = victim->GetVID();
	auto it = p->exposed.find(victim->GetVID());
	if (it != p->exposed.end())
	{
		if (Expired(get_dword_time(), it->second))
			p->exposed.erase(it);
		else
			dam = Scale(dam, 10000 + p->exposedBps);
	}
	return dam;
}

int CRuneEngine::OnTakeDamage(LPCHARACTER ch, LPCHARACTER attacker, int dam)
{
	auto it = ch ? m_shields.find(ch->GetPlayerID()) : m_shields.end();
	if (it == m_shields.end() || dam <= 0)
		return dam;
	Shield s = it->second;
	if (Expired(get_dword_time(), s.until))
	{
		m_shields.erase(it);
		return dam;
	}
	const int64_t absorbed = std::min<int64_t>(s.pool, dam);
	it->second.pool -= absorbed;
	dam -= int(absorbed);
	if (it->second.pool <= 0)
	{
		m_shields.erase(it);
		// Awakened Pulse Shield: a broken shield strikes back at the attacker.
		if (s.retort > 0 && attacker && !attacker->IsPC())
			if (LPCHARACTER owner = CHARACTER_MANAGER::instance().FindByPID(s.owner))
				if (owner->GetMapIndex() == attacker->GetMapIndex())
					Hit(owner, attacker, s.retort);
	}
	return dam;
}

void CRuneEngine::Pulse()
{
	const uint32_t now = get_dword_time();
	std::vector<Pending> pending;
	pending.swap(m_pending);
	for (const auto& e : pending)
	{
		auto it = m_players.find(e.pid);
		if (it == m_players.end() || !it->second.ch)
			continue;
		Player& p = it->second;
		LPCHARACTER victim = Victim(e.vid, p.ch);
		if (victim && e.trigger == Trigger::Crit)
			p.lastVictim = e.vid;
		p.eventX = e.x; p.eventY = e.y; p.eventPos = true;
		Dispatch(p, e.trigger, victim);
		p.eventPos = false;
	}
	for (auto& entry : m_players)
	{
		Player& p = entry.second;
		LPCHARACTER ch = p.ch;
		if (!ch || ch->IsDead())
			continue;
		for (size_t i = 0; i < p.burns.size();)
		{
			Burn& b = p.burns[i];
			LPCHARACTER v = Victim(b.vid, ch);
			if (!v && b.spread && !Expired(now, b.until))
			{
				// Awakened Flint: the burn of a dead target moves to the nearest enemy, once.
				LPCHARACTER last = CHARACTER_MANAGER::instance().Find(b.vid);
				const int32_t x = last ? last->GetX() : ch->GetX(), y = last ? last->GetY() : ch->GetY();
				LPCHARACTER next = nullptr;
				ForTargets(ch, x, y, b.spread, 1, b.vid, [&](LPCHARACTER t) { next = t; });
				if (next)
				{
					b.vid = next->GetVID(); b.spread = 0; v = next;
				}
			}
			if (!v || Expired(now, b.until))
			{
				p.burns.erase(p.burns.begin() + i);
				continue;
			}
			if (Expired(now, b.next))
			{
				b.next += 1000;
				Hit(ch, v, b.tick);
			}
			++i;
		}
		for (size_t i = 0; i < p.delayed.size();)
		{
			const Delayed d = p.delayed[i];
			if (!Expired(now, d.at))
			{
				++i;
				continue;
			}
			p.delayed.erase(p.delayed.begin() + i);
			if (LPCHARACTER v = Victim(d.vid, ch))
			{
				Fx(ch, Action::Repeat, 0, v->GetVID(), v->GetX(), v->GetY(), 0);
				Hit(ch, v, d.dam);
				if (d.second)
					ForTargets(ch, v->GetX(), v->GetY(), d.second, 1, v->GetVID(), [&](LPCHARACTER t) { Hit(ch, t, d.dam); });
			}
		}
		for (size_t i = 0; i < p.orbs.size();)
		{
			const Orb& o = p.orbs[i];
			if (Expired(now, o.until))
			{
				p.orbs.erase(p.orbs.begin() + i);
				continue;
			}
			if (Dist2(ch->GetX(), ch->GetY(), o.x, o.y) <= int64_t(p.pickRadius) * p.pickRadius)
			{
				ch->PointChange(POINT_SP, o.sp);
				p.orbs.erase(p.orbs.begin() + i);
				continue;
			}
			++i;
		}
		for (size_t i = 0; i < p.rings.size();)
		{
			Ring& r = p.rings[i];
			if (Expired(now, r.until))
			{
				p.rings.erase(p.rings.begin() + i);
				continue;
			}
			if (Expired(now, r.next))
			{
				r.next = now + 1000;
				ForTargets(ch, r.x, r.y, r.radius, 16, 0, [&](LPCHARACTER v) { Slow(v, 2, r.slow / 100); });
			}
			++i;
		}
		for (auto it = p.exposed.begin(); it != p.exposed.end();)
			it = Expired(now, it->second) ? p.exposed.erase(it) : std::next(it);
		bool cooling = false;
		for (const auto& s : p.circle.slot)
			cooling |= s.rune && !Expired(now, s.readyAt);
		if (cooling)
			p.stateDirty = true;
		SendState(p, now);
		if (p.dirty && Expired(now, p.flushAt))
		{
			p.flushAt = now + 30000;
			Flush(p);
		}
	}
	for (auto it = m_shields.begin(); it != m_shields.end();)
		it = Expired(now, it->second.until) ? m_shields.erase(it) : std::next(it);
}
#endif
