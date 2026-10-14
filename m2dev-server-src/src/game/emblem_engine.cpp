#include "stdafx.h"
#ifdef ENABLE_EMBLEM_V2
#include "emblem_engine.h"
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
#include "vector.h"
#include "common/seal_vault.h"
#include "PetSystem.h"
#include <algorithm>
#include <climits>
#include <cmath>

using namespace Emblem;

namespace {
enum FieldKind : uint8_t { FieldLine = 1, FieldShadow, FieldTrap, FieldEmber, FieldSpirit };
enum EventKind : uint8_t { EvTempoFourth = 1, EvWindOut, EvWindReturn, EvPhantom, EvPhantomDragon, EvHunterEcho };
constexpr uint32_t SealBase = 205000;

bool Expired(uint32_t now, uint32_t deadline) { return int32_t(now - deadline) >= 0; }
Point Pos(LPCHARACTER ch) { return {double(ch->GetX()), double(ch->GetY())}; }
bool Boss(LPCHARACTER v) { return v->GetMobRank() >= MOB_RANK_BOSS || v->IsStone(); }
bool IsSkillDamage(int type)
{
	return type == DAMAGE_TYPE_MELEE || type == DAMAGE_TYPE_RANGE || type == DAMAGE_TYPE_FIRE || type == DAMAGE_TYPE_ICE ||
		type == DAMAGE_TYPE_ELEC || type == DAMAGE_TYPE_MAGIC;
}
int Bits(uint8_t v) { int n = 0; for (; v; v &= uint8_t(v - 1)) ++n; return n; }
bool IsRealHit(int type) { return type != DAMAGE_TYPE_POISON && type != DAMAGE_TYPE_NONE; }
// Crowd control never reaches bosses or stones and always respects immunity flags.
void Slow(LPCHARACTER v, int seconds)
{
	if (!v || v->IsDead() || Boss(v) || v->IsImmune(IMMUNE_SLOW) || v->IsAffectFlag(AFF_SLOW))
		return;
	v->AddAffect(AFFECT_SLOW, POINT_MOV_SPEED, -30, AFF_SLOW, seconds, 0, true);
}
void Stun(LPCHARACTER v, int seconds)
{
	if (!v || v->IsDead() || Boss(v) || v->IsImmune(IMMUNE_STUN) || v->IsAffectFlag(AFF_STUN))
		return;
	v->AddAffect(AFFECT_STUN, POINT_NONE, 0, AFF_STUN, seconds, 0, true);
}
LPCHARACTER Victim(uint32_t vid, LPCHARACTER ch)
{
	LPCHARACTER v = vid ? CHARACTER_MANAGER::instance().Find(vid) : nullptr;
	if (!v || v->IsDead() || v->IsPC() || v->GetMapIndex() != ch->GetMapIndex())
		return nullptr;
	return v;
}
}

// ---------------------------------------------------------------------------------------
CEmblemEngine::Player* CEmblemEngine::Get(LPCHARACTER ch)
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

void CEmblemEngine::Build(Player& p)
{
	LPCHARACTER ch = p.ch;
	const int8_t oldCore = p.build.core;
	p.build = {};
	for (uint8_t i = 0; i < SealVault::SlotCount; ++i)
	{
		LPITEM item = ch->GetWear(WEAR_MAX_NUM + i);
		if (!item || !item->IsSeal())
			continue;
		const uint8_t feed = uint8_t(MINMAX(0, int(item->GetSocket(0)), int(MaxFeed)));
		switch (item->GetSubType())
		{
			case SEAL_SCHOOL:
			{
				const uint32_t index = item->GetVnum() - SealBase;
				const uint8_t school = uint8_t(item->GetValue(0)), role = uint8_t(index % 10);
				// Seals of another job/skill group stay worn but do nothing (skill group can change).
				if (school >= SchoolCount || role >= RoleCount || item->GetValue(2) != ch->GetJob() || item->GetValue(3) != ch->GetSkillGroup())
					break;
				p.build.present[school][role] = uint8_t(feed + 1);
				if (role == Core)
					p.build.core = int8_t(school);
				break;
			}
			case SEAL_OATH:
				if (item->GetValue(0) >= 0 && item->GetValue(0) < OathCount)
					p.build.oath[item->GetValue(0)] = uint8_t(feed + 1);
				break;
			case SEAL_COMPANION:
				if (item->GetValue(0) >= Collector && item->GetValue(0) <= Hunter)
				{
					p.build.companion = int8_t(item->GetValue(0));
					p.build.companionFeed = feed;
				}
				break;
			default:
				break; // Memory (K10) arrives with its own collection system.
		}
	}
	if (oldCore != p.build.core)
	{
		p.stacks = 0; p.marks.clear(); p.fields.clear(); p.events.clear(); p.charge = 0; p.links.clear();
	}
	p.equippedAt = get_dword_time();
	SendState(p, true);
}

void CEmblemEngine::Refresh(LPCHARACTER ch)
{
	if (Player* p = Get(ch))
		Build(*p);
}

void CEmblemEngine::Remove(LPCHARACTER ch)
{
	if (ch && ch->IsPC())
		m_players.erase(ch->GetPlayerID());
}

void CEmblemEngine::Clear(LPCHARACTER ch)
{
	auto it = ch ? m_players.find(ch->GetPlayerID()) : m_players.end();
	if (it == m_players.end())
		return;
	Player& p = it->second;
	p.stacks = 0; p.marks.clear(); p.fields.clear(); p.events.clear(); p.charge = 0; p.links.clear();
	p.shieldPool = 0; p.empoweredUntil = 0; p.tempoCast = 0; p.roadSteps = 0; p.insight = 0;
	SendState(p, true);
}

// ---------------------------------------------------------------------------------------
int CEmblemEngine::Base(LPCHARACTER ch, uint8_t school) const
{
	return KindOf(school) == Kind::Magic ? ch->GetPoint(POINT_MAGIC_ATT_GRADE) : ch->GetPoint(POINT_ATT_GRADE);
}

int CEmblemEngine::SkillBase(LPCHARACTER ch, uint8_t school) const
{
	return Scale(Base(ch, school), SkillScale[school < SchoolCount ? school : 0]);
}

uint8_t CEmblemEngine::CoreFeed(const Player& p) const
{
	return p.build.core >= 0 ? p.build.Feed(uint8_t(p.build.core), Core) : 0;
}

Resonance CEmblemEngine::Res(const Player& p, uint8_t school) const
{
	return ResonanceOf(p.build.Count(school));
}

uint8_t CEmblemEngine::Cap(const Player& p, uint8_t school) const
{
	if (school == 12) // K: Ejderha Nefesi burn cap stays 5
		return BaseCap[school];
	uint8_t bonus = CapBonus(Res(p, school));
#ifdef ENABLE_SKILL_MARKS
	// Ekol Damgası (Odak family) on any skill of this school: main resource cap +1.
	if (p.ch && school < SchoolCount)
		for (uint32_t skill : Skills[JobOf(school)][GroupOf(school) - 1].skills)
			if (skill && SkillMark::Has(p.ch->GetSkillMarks(skill), SkillMark::SchoolMark))
			{
				++bonus;
				break;
			}
#endif
	return uint8_t(BaseCap[school] + bonus);
}

template <class F>
void CEmblemEngine::ForTargets(LPCHARACTER ch, int32_t x, int32_t y, int radius, int cap, F&& f)
{
	if (!ch->GetSectree() || cap <= 0)
		return;
	struct Collect
	{
		LPCHARACTER ch; int32_t x, y; int64_t r2; std::vector<std::pair<int64_t, uint32_t>> found;
		void operator()(LPENTITY ent)
		{
			if (!ent->IsType(ENTITY_CHARACTER))
				return;
			LPCHARACTER v = static_cast<LPCHARACTER>(ent);
			if (v == ch || v->IsPC() || v->IsDead() || !battle_is_attackable(ch, v))
				return;
			const int64_t dx = int64_t(v->GetX()) - x, dy = int64_t(v->GetY()) - y, d2 = dx * dx + dy * dy;
			if (d2 <= r2)
				found.emplace_back(d2, v->GetVID());
		}
	} c{ch, x, y, int64_t(radius) * radius, {}};
	ch->GetSectree()->ForEachAround(c);
	std::sort(c.found.begin(), c.found.end());
	int n = 0;
	// Targets are resolved again by VID: a hit may kill or remove an earlier one.
	for (const auto& entry : c.found)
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

bool CEmblemEngine::Hit(LPCHARACTER ch, LPCHARACTER victim, int dam, uint8_t school)
{
	if (!ch || !victim || victim == ch || victim->IsPC() || victim->IsDead() || dam <= 0 || !battle_is_attackable(ch, victim))
		return false;
	if (Player* p = Get(ch))
		if (p->build.Has(school, Focus))
			dam = Scale(dam, 10000 + Lerp(800, 1500, p->build.Feed(school, Focus)));
	++m_guard;
	victim->Damage(ch, dam, school < SchoolCount && KindOf(school) == Kind::Magic ? DAMAGE_TYPE_MAGIC : DAMAGE_TYPE_MELEE);
	--m_guard;
	return true;
}

void CEmblemEngine::Fx(LPCHARACTER ch, uint16_t effect, uint32_t vid, int32_t x, int32_t y, uint16_t radius)
{
	EmblemNet::Vfx fx{};
	fx.vid = vid; fx.effectId = effect; fx.x = x; fx.y = y; fx.radius = radius;
	ch->PacketAround(&fx, sizeof(fx));
}

void CEmblemEngine::SendState(Player& p, bool force)
{
	LPCHARACTER ch = p.ch;
	if (!ch || !ch->GetDesc())
		return;
	EmblemNet::State st{};
	const uint32_t now = get_dword_time();
	if (p.build.core >= 0)
	{
		const uint8_t school = uint8_t(p.build.core);
		st.resourceType = uint8_t(school + 1);
		st.maxStacks = Cap(p, school);
		st.stacks = p.stacks;
		if (school == 15 || school == 11)
			st.stacks = uint8_t(std::min<int64_t>(255, school == 15 ? p.charge / MAX(1, Base(ch, school)) : p.stacks));
		uint8_t fields = 0;
		for (const auto& f : p.fields)
			fields += f.kind ? 1 : 0;
		st.charges = fields;
		st.maxCharges = school == 4 ? (Res(p, 4) == Resonance::Mastery ? 2 : 1) : school == 7 ? 6 : school == 10 ? 2 : school == 2 ? 2 : 0;
		const Resonance r = Res(p, school);
		st.flags |= r == Resonance::Mastery ? EmblemNet::Mastery : r == Resonance::Small ? EmblemNet::Small : 0;
		if (school == 0 && p.tempoCast && now - p.tempoCast < 1250)
		{
			st.flags |= EmblemNet::WindowOpen;
			st.totalMs = 1250;
			st.remainingMs = 1250 - (now - p.tempoCast);
		}
		if (school == 15 && p.shieldMode)
			st.flags |= EmblemNet::ShieldMode;
	}
	uint8_t slot = 0;
	for (uint8_t o = 0; o < OathCount && slot < 3; ++o)
		if (p.build.HasOath(o))
		{
			if (OathKept(p, o, now))
				st.flags |= uint16_t(EmblemNet::OathBase << slot);
			++slot;
		}
	const uint32_t sig = (uint32_t(st.resourceType) << 24) ^ (uint32_t(st.stacks) << 16) ^ (uint32_t(st.charges) << 8) ^ st.flags ^ (st.flags & EmblemNet::WindowOpen ? p.tempoCast : 0);
	if (!force && sig == p.lastStateSig)
		return;
	p.lastStateSig = sig;
	ch->GetDesc()->Packet(&st, sizeof(st));
}

// ---------------------------------------------------------------------------------------
void CEmblemEngine::ModifyCast(LPCHARACTER ch, uint32_t skill, int& cooldownMs, int& sp)
{
	Player* p = Get(ch);
	if (!p)
		return; // marks apply without seals, so an empty build is not an early exit here
	const Supports s = SupportsFor(p->build, skill);
	int32_t cdBps = s.cooldownBps;
	int32_t spBps = s.spBps;
#ifdef ENABLE_SKILL_MARKS
	const uint8_t marks = ch->GetSkillMarks(skill);
	if (SkillMark::Has(marks, SkillMark::ShortBreath))
		cdBps += SkillMark::ShortBreathCooldownBps;
	if (SkillMark::Has(marks, SkillMark::Thrift))
		spBps = MIN(5000, spBps + SkillMark::ThriftSpBps);
#endif
	if (p->build.HasOath(Measure) && OathKept(*p, Measure, get_dword_time()))
		cdBps += Lerp(OathGrace[Measure].lo, OathGrace[Measure].hi, p->build.OathFeed(Measure));
	if (cdBps > 4000)
		cdBps = 4000;
	if (cooldownMs > 0)
		cooldownMs = ApplyReduction(cooldownMs, cdBps, MIN(cooldownMs, int(MinCooldownMs)));
	if (sp > 0)
		sp = ApplyReduction(sp, spBps, 0);
	p->cooldownMs[skill] = cooldownMs;
}

void CEmblemEngine::OnPotion(LPCHARACTER ch)
{
	if (Player* p = Get(ch))
	{
		p->lastPotion = get_dword_time();
		p->potionUsed = true;
	}
}

void CEmblemEngine::OnInput(LPCHARACTER ch, const EmblemNet::Input& input)
{
	Player* p = Get(ch);
	if (!p || ch->IsDead())
		return;
	const uint32_t now = get_dword_time();
	if (input.action == EmblemNet::CurrentShieldMode)
	{
		if (p->build.core == 15)
		{
			p->shieldMode = !p->shieldMode;
			SendState(*p, true);
		}
		return;
	}
	// Tempo: the server clock decides whether the press landed in a window.
	if (p->build.core != 0 || !p->tempoCast)
		return;
	const int wave = TempoWave(now - p->tempoCast);
	if (wave < 0 || (p->tempoMask & (1 << wave)))
		return;
	p->tempoMask |= uint8_t(1 << wave);
	LPCHARACTER v = Victim(p->tempoVid, ch);
	if (!v || DISTANCE_APPROX(v->GetX() - ch->GetX(), v->GetY() - ch->GetY()) > 600)
		return;
	const int dam = Scale(SkillBase(ch, 0), Lerp(CoreDamage[0].lo, CoreDamage[0].hi, CoreFeed(*p)));
	Hit(ch, v, dam, 0);
	Fx(ch, EmblemNet::FxTempo, v->GetVID(), v->GetX(), v->GetY(), 0);
	p->stacks = uint8_t(MIN(int(Cap(*p, 0)), p->stacks + 1));
	p->stacksExpire = now + 8000;
	if (wave == 2 && p->tempoTwin)
	{
		p->tempoTwin = false;
		ForTargets(ch, v->GetX(), v->GetY(), 300, 2, [&](LPCHARACTER t) { if (t != v) Hit(ch, t, dam, 0); });
	}
	if (p->tempoMask == 7 && Res(*p, 0) == Resonance::Mastery)
	{
		Event e; e.at = now + 350; e.kind = EvTempoFourth; e.vid = v->GetVID(); e.amount = Scale(SkillBase(ch, 0), 6000);
		p->events.push_back(e);
	}
	SendState(*p);
}

void CEmblemEngine::OnSkillCast(LPCHARACTER ch, uint32_t skill, LPCHARACTER victim)
{
	Player* p = Get(ch);
	if (!p || ch->IsDead())
		return;
	const uint32_t now = get_dword_time();
	if (victim == ch || (victim && victim->IsPC() && (skill != 109 && skill != 110)))
		victim = victim && victim->IsPC() && (skill == 109 || skill == 110) ? victim : nullptr;

	// Oath bookkeeping (K9).
	if (p->build.HasOath(Harmony))
		HarmonyCast(p->harmony, skill, now);
	if (p->build.HasOath(Patience) && PatienceReady(p->patience, now))
	{
		p->patienceBoost = now + 1500;
		p->patience.lastProc = now;
	}
	p->patience.lastSkill = now;
	p->patience.hitSince = false;
	if (p->build.HasOath(Road) && p->roadSteps)
	{
		p->roadBoostSteps = p->roadSteps;
		p->roadBoostUntil = now + 1500;
		p->roadSteps = 0;
	}
	p->lastSkill = skill;
	p->lastSkillAt = now;
	if (p->build.core < 0)
		return;

	const uint8_t school = uint8_t(p->build.core);
	if (!SkillOfSchool(school, skill))
		return;
	const uint8_t feed = CoreFeed(*p);
	Supports sup = SupportsFor(p->build, skill);
#ifdef ENABLE_SKILL_MARKS
	if (SkillMark::Has(ch->GetSkillMarks(skill), SkillMark::Multi))
		sup.extraTargets = uint8_t(sup.extraTargets + SkillMark::MultiTargets);
#endif
	int32_t radiusBps = 10000 + sup.radiusBps;
	if (p->roadBoostSteps && !Expired(now, p->roadBoostUntil))
		radiusBps += p->roadBoostSteps * Lerp(OathGrace[Road].lo, OathGrace[Road].hi, p->build.OathFeed(Road));
	auto R = [&](int r) { return Scale(r, radiusBps); };
	const int extra = sup.extraTargets;
	const int base = Base(ch, school);
	const int skillBase = SkillBase(ch, school);
	const Resonance res = Res(*p, school);
	const int32_t x = ch->GetX(), y = ch->GetY();
	float dx = 0, dy = 0;

	switch (school)
	{
		case 0: // Kızıl Tempo
			if (skill != 1)
				break;
			if (p->stacks >= Cap(*p, 0))
			{
				p->tempoTwin = true;
				p->stacks = 0;
			}
			p->tempoCast = now;
			p->tempoVid = victim ? victim->GetVID() : 0;
			p->tempoMask = 0;
			p->stacksExpire = now + 8000;
			SendState(*p, true);
			break;

		case 1: // Rüzgâr Çemberi: thrown ring that returns; catching it refunds 40% of the cooldown
		{
			if (skill != 2)
				break;
			GetDeltaByDegree(ch->GetRotation(), float(R(600)), &dx, &dy);
			Event out; out.at = now + 200; out.kind = EvWindOut; out.x = x; out.y = y; out.x2 = x + int32_t(dx); out.y2 = y + int32_t(dy);
			Event back = out; back.at = now + 900; back.kind = EvWindReturn;
			p->events.push_back(out);
			p->events.push_back(back);
			Fx(ch, EmblemNet::FxWindRing, ch->GetVID(), out.x2, out.y2, uint16_t(R(600)));
			break;
		}

		case 2: // Fay Hattı: Güçlü Vuruş draws a line; Şiddetli Vuruş near the line detonates it
			if (skill == 18)
			{
				GetDeltaByDegree(ch->GetRotation(), float(R(700)), &dx, &dy);
				Field f; f.kind = FieldLine; f.start = now; f.expire = now + 4000; f.x = x; f.y = y; f.x2 = x + int32_t(dx); f.y2 = y + int32_t(dy);
				if (std::count_if(p->fields.begin(), p->fields.end(), [](const Field& v) { return v.kind == FieldLine; }) >= 2)
					p->fields.erase(std::find_if(p->fields.begin(), p->fields.end(), [](const Field& v) { return v.kind == FieldLine; }));
				p->fields.push_back(f);
				Fx(ch, EmblemNet::FxFault, ch->GetVID(), f.x2, f.y2, 0);
			}
			else if (skill == 17)
			{
				const Point me = Pos(ch);
				std::vector<Field> lines;
				for (auto it = p->fields.begin(); it != p->fields.end();)
				{
					const Point a{double(it->x), double(it->y)}, b{double(it->x2), double(it->y2)};
					if (it->kind == FieldLine && (SegmentDist(me, a, b) <= 200 || (victim && SegmentDist(Pos(victim), a, b) <= 200)))
					{
						lines.push_back(*it);
						it = p->fields.erase(it);
					}
					else
						++it;
				}
				std::unordered_map<uint32_t, uint8_t> hits;
				const int dam = Scale(skillBase, Lerp(CoreDamage[2].lo, CoreDamage[2].hi, feed));
				for (const Field& f : lines)
				{
					const double len = std::sqrt(Dist2({double(f.x), double(f.y)}, {double(f.x2), double(f.y2)}));
					const int steps = MAX(1, int(len / 100));
					for (int i = 0; i <= steps; ++i)
					{
						const int32_t px = f.x + int32_t((f.x2 - f.x) * i / steps), py = f.y + int32_t((f.y2 - f.y) * i / steps);
						ForTargets(ch, px, py, 120, 8 + extra, [&](LPCHARACTER t) {
							uint8_t& n = hits[t->GetVID()];
							if (n < 2 && Hit(ch, t, dam, 2)) // at most 2 wave hits per target
								++n;
						});
						if (i % 2 == 0)
							Fx(ch, EmblemNet::FxFault, 0, px, py, 120);
					}
				}
				Point cross;
				if (res == Resonance::Mastery && lines.size() >= 2 &&
					Intersect({double(lines[0].x), double(lines[0].y)}, {double(lines[0].x2), double(lines[0].y2)},
						{double(lines[1].x), double(lines[1].y)}, {double(lines[1].x2), double(lines[1].y2)}, cross))
				{
					ForTargets(ch, int32_t(cross.x), int32_t(cross.y), 250, 8 + extra, [&](LPCHARACTER t) { Hit(ch, t, Scale(skillBase, 15000), 2); });
					Fx(ch, EmblemNet::FxFault, 0, int32_t(cross.x), int32_t(cross.y), 250);
				}
			}
			break;

		case 3: // Demir Nöbet: Kılıç Darbesi releases the guard charges as a forward wave
		{
			if (skill != 20 || !p->stacks)
				break;
			const int per = Scale(ch->GetPoint(POINT_DEF_GRADE), Lerp(CoreDamage[3].lo, CoreDamage[3].hi, feed));
			const int dam = int(std::min<int64_t>(INT_MAX, int64_t(per) * p->stacks));
			const bool stun = res == Resonance::Mastery && p->stacks >= 10;
			const Point me = Pos(ch);
			ForTargets(ch, x, y, R(500), 8 + extra, [&](LPCHARACTER t) {
				if (!InCone(me, ch->GetRotation(), 50, R(500), Pos(t)))
					return;
				if (Hit(ch, t, dam, 3) && stun)
					Stun(t, 1);
			});
			Fx(ch, EmblemNet::FxGuard, ch->GetVID(), x, y, uint16_t(R(500)));
			p->stacks = 0;
			SendState(*p);
			break;
		}

		case 4: // Gölge Eş: a shadow double; opposite-side strikes form a pincer
			if (skill == 31)
			{
				const size_t max = res == Resonance::Mastery ? 2 : 1;
				std::vector<Field>& fs = p->fields;
				while (std::count_if(fs.begin(), fs.end(), [](const Field& f) { return f.kind == FieldShadow; }) >= int(max))
					fs.erase(std::find_if(fs.begin(), fs.end(), [](const Field& f) { return f.kind == FieldShadow; }));
				Field f; f.kind = FieldShadow; f.start = now; f.expire = now + 6000; f.x = x; f.y = y;
				fs.push_back(f);
				Fx(ch, EmblemNet::FxShadow, ch->GetVID(), x, y, 0);
				SendState(*p);
			}
			else if (skill == 32 && victim)
			{
				std::vector<Point> shadows;
				for (const Field& f : p->fields)
					if (f.kind == FieldShadow)
						shadows.push_back({double(f.x), double(f.y)});
				if (shadows.empty())
					break;
				const Point vp = Pos(victim), me = Pos(ch);
				for (const Point& s : shadows)
					Hit(ch, victim, Scale(skillBase, 5000), 4); // the double repeats the strike
				bool pincer = false;
				for (const Point& s : shadows)
					pincer |= SeparationDeg(vp, me, s) >= 120;
				if (pincer)
				{
					int32_t bonus = Lerp(CoreDamage[4].lo, CoreDamage[4].hi, feed);
					if (shadows.size() >= 2 && SeparationDeg(vp, me, shadows[0]) >= 90 && SeparationDeg(vp, me, shadows[1]) >= 90 &&
						SeparationDeg(vp, shadows[0], shadows[1]) >= 90)
						bonus += 1500;
					Hit(ch, victim, Scale(skillBase, bonus), 4);
					Slow(victim, 1);
					Fx(ch, EmblemNet::FxPincer, victim->GetVID(), victim->GetX(), victim->GetY(), 0);
				}
			}
			break;

		case 5: // Toksin Simyası: cyclic reagents, Zehirli Bulut reacts them
			if (skill == 33 && victim)
			{
				Mark& m = p->marks[victim->GetVID()];
				m.reagents |= uint8_t(1 << (p->cycle % 3));
				m.expire = now + 10000;
				p->cycle = uint8_t((p->cycle + 1) % 3);
				SendState(*p);
			}
			else if (skill == 35)
			{
				std::vector<std::pair<uint32_t, uint8_t>> reacted;
				ForTargets(ch, x, y, R(600), 8 + extra, [&](LPCHARACTER t) {
					auto it = p->marks.find(t->GetVID());
					if (it == p->marks.end() || Bits(it->second.reagents) < 2)
						return;
					const uint8_t mask = it->second.reagents;
					const int32_t strength = mask == 7 ? 5000 : 10000;
					if ((mask & 3) == 3)
						Slow(t, 3);
					if ((mask & 6) == 6 && !t->FindAffect(AFFECT_EMBLEM_REACTION))
						t->AddAffect(AFFECT_EMBLEM_REACTION, POINT_DEF_GRADE, -Scale(Scale(t->GetPoint(POINT_DEF_GRADE), Lerp(1000, 1500, feed)), strength), 0, 6, 0, true);
					if ((mask & 5) == 5)
						Hit(ch, t, Scale(Scale(skillBase, Lerp(CoreDamage[5].lo, CoreDamage[5].hi, feed)), strength), 5);
					Fx(ch, EmblemNet::FxToxin, t->GetVID(), t->GetX(), t->GetY(), 0);
					reacted.emplace_back(t->GetVID(), mask);
					p->marks.erase(it);
				});
				if (res == Resonance::Mastery)
					for (const auto& r : reacted)
						if (LPCHARACTER src = Victim(r.first, ch))
							ForTargets(ch, src->GetX(), src->GetY(), 300, 4, [&](LPCHARACTER t) {
								if (t == src || p->marks.count(t->GetVID()))
									return;
								Mark m; m.reagents = r.second; m.expire = now + 10000; m.gen = 1;
								p->marks[t->GetVID()] = m;
							});
			}
			break;

		case 6: // Avcı Gözü: Odak from standing still; Tekrarlanan Atış spends it
		{
			if (skill != 46 || !victim)
				break;
			const uint8_t focus = p->stacks;
			int total = 0;
			for (uint8_t i = 0; i < focus; ++i)
				if (Hit(ch, victim, Scale(base, HunterArrowBps), 6))
					total += Scale(base, HunterArrowBps);
			float fx = 0, fy = 0;
			const float angle = float(std::atan2(double(victim->GetX() - x), double(victim->GetY() - y)) * 180.0 / 3.14159265358979323846);
			GetDeltaByDegree(angle, 200.0f, &fx, &fy);
			ForTargets(ch, victim->GetX() + int32_t(fx), victim->GetY() + int32_t(fy), 150, 2, [&](LPCHARACTER t) {
				if (t != victim && Hit(ch, t, Scale(base, CoreDamage[6].lo), 6))
					total += Scale(base, CoreDamage[6].lo);
			});
			if (res == Resonance::Mastery && focus >= 6 && total > 0)
			{
				Event e; e.at = now + 300; e.kind = EvHunterEcho; e.vid = victim->GetVID(); e.amount = Scale(total, 4000);
				p->events.push_back(e);
			}
			if (focus)
				Fx(ch, EmblemNet::FxHunter, victim->GetVID(), victim->GetX(), victim->GetY(), 0);
			p->stacks = 0;
			p->lastFocus = now;
			SendState(*p);
			break;
		}

		case 7: // Tuzakçı: Ok Yağmuru plants traps, Zehirli Ok sets them all off
			if (skill == 47)
			{
				const int count = 1 + feed / 2;
				const int32_t cx = victim ? victim->GetX() : x, cy = victim ? victim->GetY() : y;
				for (int i = 0; i < count; ++i)
				{
					if (std::count_if(p->fields.begin(), p->fields.end(), [](const Field& f) { return f.kind == FieldTrap; }) >= Cap(*p, 7))
						p->fields.erase(std::find_if(p->fields.begin(), p->fields.end(), [](const Field& f) { return f.kind == FieldTrap; }));
					float ox = 0, oy = 0;
					GetDeltaByDegree(float(i * 120), count > 1 ? 120.0f : 0.0f, &ox, &oy);
					Field f; f.kind = FieldTrap; f.start = now; f.expire = now + 6000; f.x = cx + int32_t(ox); f.y = cy + int32_t(oy); f.radius = uint16_t(R(150));
					p->fields.push_back(f);
				}
				SendState(*p);
			}
			else if (skill == 50)
			{
				std::vector<Field> traps;
				for (auto it = p->fields.begin(); it != p->fields.end();)
					if (it->kind == FieldTrap) { traps.push_back(*it); it = p->fields.erase(it); }
					else ++it;
				for (Field& f : traps)
					Detonate(*p, f, now);
				SendState(*p);
			}
			break;

		case 8: // Hayalet Kılıç: a ghost copy repeats Parmak Darbesi
			if (skill == 61 && victim)
			{
				const int copies = ch->IsAffectFlag(AFF_GWIGUM) ? 2 : 1;
				for (int i = 0; i < copies; ++i)
				{
					Event e; e.at = now + 800 + i * 300; e.kind = EvPhantom; e.vid = victim->GetVID(); e.amount = Scale(skillBase, Lerp(CoreDamage[8].lo, CoreDamage[8].hi, feed));
					p->events.push_back(e);
				}
			}
			else if (skill == 62 && res == Resonance::Mastery)
			{
				Event e; e.at = now + 800; e.kind = EvPhantomDragon; e.x = x; e.y = y; e.amount = Scale(skillBase, 3000);
				p->events.push_back(e);
			}
			break;

		case 9: // Borç Mührü: Büyü Çözme marks; damage is recorded and repaid on expiry
			if (skill != 66)
				break;
			ForTargets(ch, x, y, R(500), Cap(*p, 9) + extra, [&](LPCHARACTER t) {
				Mark m; m.expire = now + 6000;
				p->marks[t->GetVID()] = m;
				Fx(ch, EmblemNet::FxDebt, t->GetVID(), t->GetX(), t->GetY(), 0);
			});
			SendState(*p);
			break;

		case 10: // Kor Halkası: Ateş Vuruşu lays a ring, Karanlık Küre consumes it
			if (skill == 77)
			{
				if (std::count_if(p->fields.begin(), p->fields.end(), [](const Field& f) { return f.kind == FieldEmber; }) >= Cap(*p, 10))
					p->fields.erase(std::find_if(p->fields.begin(), p->fields.end(), [](const Field& f) { return f.kind == FieldEmber; }));
				Field f; f.kind = FieldEmber; f.start = now; f.expire = now + 5000; f.nextTick = now + 500;
				f.x = victim ? victim->GetX() : x; f.y = victim ? victim->GetY() : y; f.radius = uint16_t(R(400));
				p->fields.push_back(f);
				Fx(ch, EmblemNet::FxEmber, 0, f.x, f.y, f.radius);
				SendState(*p);
			}
			else if (skill == 81)
			{
				const Point at = victim ? Pos(victim) : Pos(ch);
				for (auto it = p->fields.begin(); it != p->fields.end(); ++it)
				{
					if (it->kind != FieldEmber || Dist2(at, {double(it->x), double(it->y)}) > double(it->radius) * it->radius)
						continue;
					Field ring = *it;
					p->fields.erase(it);
					const int32_t left = int32_t(std::min<uint32_t>(5000, ring.expire - now));
					const int32_t bps = MAX(7500, int32_t(int64_t(Lerp(15000, 22000, feed)) * left / 5000));
					ForTargets(ch, ring.x, ring.y, ring.radius, 12 + extra, [&](LPCHARACTER t) { Hit(ch, t, Scale(base, bps), 10); });
					Fx(ch, EmblemNet::FxEmber, 0, ring.x, ring.y, uint16_t(ring.radius * 2));
					if (res == Resonance::Mastery && ring.gen == 0)
					{
						Field child = ring; child.gen = 1; child.start = now; child.expire = now + 5000; child.nextTick = now + 500; child.radius = uint16_t(ring.radius / 2);
						p->fields.push_back(child);
					}
					SendState(*p);
					break;
				}
			}
			break;

		case 11: // Ruh Kafesi: orbiting spirits strike the nearest enemy each second
			if (skill == 78)
			{
				p->fields.erase(std::remove_if(p->fields.begin(), p->fields.end(), [](const Field& f) { return f.kind == FieldSpirit; }), p->fields.end());
				const int count = MIN(int(Cap(*p, 11)) + (res == Resonance::Mastery ? 1 : 0), 1 + feed / 2 + (res == Resonance::Mastery ? 1 : 0));
				for (int i = 0; i < count; ++i)
				{
					Field f; f.kind = FieldSpirit; f.start = now; f.expire = now + 10000; f.nextTick = now + 1000 + i * 150; f.radius = uint16_t(R(500));
					p->fields.push_back(f);
				}
				SendState(*p);
			}
			break;

		case 12: // Ejderha Nefesi: Ejderha Atışı stacks embers, Ejderha Kükremesi bursts them in a cone
			if (skill == 92 && victim)
			{
				Mark& m = p->marks[victim->GetVID()];
				m.stacks = uint8_t(MIN(5, m.stacks + 1));
				m.expire = now + 8000;
			}
			else if (skill == 93)
			{
				const double half = 30.0 + (sup.extraTargets ? 7.5 * sup.extraTargets : 0.0);
				const Point me = Pos(ch);
				std::vector<std::pair<uint32_t, uint8_t>> spread;
				for (auto it = p->marks.begin(); it != p->marks.end();)
				{
					LPCHARACTER t = Victim(it->first, ch);
					if (!t) { it = p->marks.erase(it); continue; }
					if (InCone(me, ch->GetRotation(), half, R(600), Pos(t)))
					{
						Hit(ch, t, Scale(skillBase, Lerp(CoreDamage[12].lo, CoreDamage[12].hi, feed) * it->second.stacks), 12);
						Fx(ch, EmblemNet::FxBreath, t->GetVID(), t->GetX(), t->GetY(), 0);
						it = p->marks.erase(it);
					}
					else
					{
						if (res == Resonance::Mastery && it->second.gen == 0)
							spread.emplace_back(it->first, it->second.stacks);
						++it;
					}
				}
				for (const auto& s : spread)
					if (LPCHARACTER src = Victim(s.first, ch))
						ForTargets(ch, src->GetX(), src->GetY(), 300, 4, [&](LPCHARACTER t) {
							if (t == src || p->marks.count(t->GetVID()))
								return;
							Mark m; m.stacks = s.second; m.expire = now + 8000; m.gen = 1;
							p->marks[t->GetVID()] = m;
						});
			}
			break;

		case 13: // Muska Ağı: charms on three nearby targets span a triangle field
			if (skill == 91 && victim)
			{
				if (p->marks.size() >= Cap(*p, 13) && !p->marks.count(victim->GetVID()))
				{
					auto oldest = std::min_element(p->marks.begin(), p->marks.end(), [](const auto& a, const auto& b) { return a.second.expire < b.second.expire; });
					p->marks.erase(oldest);
				}
				Mark& m = p->marks[victim->GetVID()];
				m.expire = now + 6000;
				Fx(ch, EmblemNet::FxCharm, victim->GetVID(), victim->GetX(), victim->GetY(), 0);
				SendState(*p);
			}
			break;

		case 14: // Fırtına Yükü: Şimşek Çağırma overloads targets with 3+ charges
		{
			if (skill != 107)
				break;
			std::vector<uint32_t> charged;
			for (auto& m : p->marks)
				if (m.second.stacks >= 3)
					charged.push_back(m.first);
			const int dam = Scale(skillBase, Lerp(CoreDamage[14].lo, CoreDamage[14].hi, feed));
			int chains = res == Resonance::Mastery ? 3 : 0;
			for (uint32_t vid : charged)
			{
				LPCHARACTER t = Victim(vid, ch);
				p->marks.erase(vid);
				if (!t || DISTANCE_APPROX(t->GetX() - x, t->GetY() - y) > R(800))
					continue;
				Hit(ch, t, dam, 14);
				Stun(t, 1);
				Fx(ch, EmblemNet::FxOverload, t->GetVID(), t->GetX(), t->GetY(), 0);
				// 6-piece: the explosion sets off the next charged target (max 3 chains).
				while (chains > 0)
				{
					auto next = std::find_if(p->marks.begin(), p->marks.end(), [](const auto& m) { return m.second.stacks >= 1; });
					if (next == p->marks.end())
						break;
					LPCHARACTER n = Victim(next->first, ch);
					p->marks.erase(next);
					--chains;
					if (n && Hit(ch, n, dam, 14))
						Fx(ch, EmblemNet::FxOverload, n->GetVID(), n->GetX(), n->GetY(), 0);
				}
			}
			SendState(*p);
			break;
		}

		case 15: // Yaşam Akımı: link allies; Şimşek Atma discharges the stored current
			if ((skill == 109 || skill == 110) && victim && victim->IsPC() && victim != ch && ch->GetParty() && victim->GetParty() == ch->GetParty() &&
				DISTANCE_APPROX(victim->GetX() - x, victim->GetY() - y) <= R(1500))
			{
				if (p->links.size() >= 4 && !p->links.count(victim->GetPlayerID()))
					p->links.erase(std::min_element(p->links.begin(), p->links.end(), [](const auto& a, const auto& b) { return a.second < b.second; }));
				p->links[victim->GetPlayerID()] = now + 10000 + (sup.extraTargets ? 3000 : 0);
				Fx(ch, EmblemNet::FxCurrent, victim->GetVID(), victim->GetX(), victim->GetY(), 0);
			}
			else if (skill == 106 && p->charge > 0)
			{
				const int amount = int(std::min<int64_t>(INT_MAX, p->charge));
				p->charge = 0;
				if (p->shieldMode)
				{
					std::vector<LPCHARACTER> allies{ch};
					for (const auto& l : p->links)
						if (LPCHARACTER a = CHARACTER_MANAGER::instance().FindByPID(l.first))
							if (!Expired(now, l.second) && a->GetMapIndex() == ch->GetMapIndex() && !a->IsDead())
								allies.push_back(a);
					if (res != Resonance::Mastery) // base: the most wounded linked ally; mastery: everyone
					{
						auto low = std::min_element(allies.begin(), allies.end(), [](LPCHARACTER a, LPCHARACTER b) {
							return int64_t(a->GetHP()) * MAX(1, b->GetMaxHP()) < int64_t(b->GetHP()) * MAX(1, a->GetMaxHP()); });
						allies = {*low};
					}
					for (LPCHARACTER a : allies)
						if (Player* ap = Get(a))
						{
							ap->shieldPool = std::min<int64_t>(int64_t(a->GetMaxHP()) / 2, ap->shieldPool + amount);
							ap->shieldExpire = now + 6000;
							Fx(ch, EmblemNet::FxCurrent, a->GetVID(), a->GetX(), a->GetY(), 1);
						}
				}
				else if (victim && !victim->IsPC())
				{
					Hit(ch, victim, amount, 15);
					Fx(ch, EmblemNet::FxCurrent, victim->GetVID(), victim->GetX(), victim->GetY(), 0);
				}
				if (Player* self = Get(ch)) // allies may have been inserted: p can be stale
					SendState(*self, true);
				return;
			}
			break;
	}
}

// ---------------------------------------------------------------------------------------
int CEmblemEngine::OnDealDamage(LPCHARACTER ch, LPCHARACTER victim, int dam, int type)
{
	if (m_guard || dam <= 0 || !ch || !victim || victim->IsPC())
		return dam;
	const uint32_t now = get_dword_time();

	// Life Current: linked allies charge their shaman (any damage they deal, PvE only).
	if (ch->GetParty())
		for (auto& kv : m_players)
		{
			Player& s = kv.second;
			if (s.build.core != 15 || !s.ch || s.ch == ch || s.ch->GetMapIndex() != ch->GetMapIndex())
				continue;
			auto l = s.links.find(ch->GetPlayerID());
			if (l == s.links.end() || Expired(now, l->second))
				continue;
			int32_t bps = Lerp(CoreDamage[15].lo, CoreDamage[15].hi, CoreFeed(s));
			if (Res(s, 15) == Resonance::Mastery)
				bps += 300 * int32_t(s.links.size());
			s.charge = std::min<int64_t>(int64_t(Base(s.ch, 15)) * 50, s.charge + Scale(dam, bps));
		}

	Player* p = Get(ch);
	if (!p)
		return dam;
#ifdef ENABLE_SKILL_MARKS
	// Keskin Damga / Kan Bedeli: damage of the marked skill (attributed to the last accepted cast).
	if (IsSkillDamage(type) && p->lastSkill && now - p->lastSkillAt < 1500)
	{
		const uint8_t marks = ch->GetSkillMarks(p->lastSkill);
		int32_t markBps = 0;
		if (SkillMark::Has(marks, SkillMark::Sharp))
			markBps += SkillMark::SharpDamageBps;
		if (SkillMark::Has(marks, SkillMark::BloodPrice))
			markBps += SkillMark::BloodDamageBps;
		if (markBps)
			dam = Scale(dam, 10000 + markBps);
	}
#endif
	if (p->build.Empty())
		return dam;
	if (Boss(victim))
	{
		p->lastBossEngage = now;
		p->lastBossVid = victim->GetVID();
	}
	if (type == DAMAGE_TYPE_NORMAL || type == DAMAGE_TYPE_NORMAL_RANGE)
		p->patience.hitSince = true;

	// Core bookkeeping on regular damage.
	if (p->build.core == 9)
	{
		auto it = p->marks.find(victim->GetVID());
		if (it != p->marks.end())
			it->second.recorded = std::min<int64_t>(INT_MAX, it->second.recorded + dam);
	}
	else if (p->build.core == 14 && p->lastSkill == 108 && now - p->lastSkillAt < 1500 && IsSkillDamage(type))
	{
		Mark& m = p->marks[victim->GetVID()];
		m.stacks = uint8_t(MIN(int(Cap(*p, 14)), m.stacks + 1));
		m.expire = now + 8000;
	}

	// Oath graces (K9), summed in basis points and applied once.
	int32_t bps = 0;
	const bool skillHit = IsSkillDamage(type);
	if (skillHit && p->build.HasOath(Harmony) && OathKept(*p, Harmony, now))
		bps += p->harmony.stacks * Lerp(OathGrace[Harmony].lo, OathGrace[Harmony].hi, p->build.OathFeed(Harmony));
	if (skillHit && p->patienceBoost && !Expired(now, p->patienceBoost))
		bps += Lerp(OathGrace[Patience].lo, OathGrace[Patience].hi, p->build.OathFeed(Patience));
	if (Boss(victim) && p->insight && !Expired(now, p->insightExpire))
		bps += p->insight * Lerp(OathGrace[Insight].lo, OathGrace[Insight].hi, p->build.OathFeed(Insight));
	if (p->build.HasOath(Hour) && OathKept(*p, Hour, now))
		bps += Lerp(OathGrace[Hour].lo, OathGrace[Hour].hi, p->build.OathFeed(Hour));
	if (p->build.HasOath(SingleBreath) && OathKept(*p, SingleBreath, now))
		bps += Lerp(OathGrace[SingleBreath].lo, OathGrace[SingleBreath].hi, p->build.OathFeed(SingleBreath));
	// Flawless raises critical damage; applied as its expected value over the own crit chance.
	if (p->build.HasOath(Flawless) && OathKept(*p, Flawless, now))
		bps += Lerp(OathGrace[Flawless].lo, OathGrace[Flawless].hi, p->build.OathFeed(Flawless)) * MINMAX(0, ch->GetPoint(POINT_CRITICAL_PCT), 100) / 100;
	return bps ? Scale(dam, 10000 + bps) : dam;
}

int CEmblemEngine::OnTakeDamage(LPCHARACTER ch, LPCHARACTER attacker, int dam, int type)
{
	if (!ch || dam <= 0 || !attacker || attacker == ch || attacker->IsPC())
		return dam;
	const uint32_t now = get_dword_time();

	// Shield Bond: a bonded party member nearby takes 10% of the hit when this player is the
	// most wounded member. The share is moved without killing the protector (HP floor 1).
	if (LPPARTY party = ch->GetParty())
	{
		struct FindBond
		{
			CEmblemEngine* e; LPCHARACTER victim; LPCHARACTER bond = nullptr; bool lowest = true;
			void operator()(LPCHARACTER m)
			{
				if (m == victim || m->IsDead() || m->GetMapIndex() != victim->GetMapIndex())
					return;
				if (int64_t(m->GetHP()) * MAX(1, victim->GetMaxHP()) < int64_t(victim->GetHP()) * MAX(1, m->GetMaxHP()))
					lowest = false;
				auto it = e->m_players.find(m->GetPlayerID());
				if (!bond && it != e->m_players.end() && it->second.build.HasOath(ShieldBond) &&
					DISTANCE_APPROX(m->GetX() - victim->GetX(), m->GetY() - victim->GetY()) <= 800)
					bond = m;
			}
		} f{this, ch};
		party->ForEachOnlineMember(f);
		if (f.bond && f.lowest)
		{
			const int share = MIN(dam / 10, MAX(0, f.bond->GetHP() - 1));
			if (share > 0)
			{
				dam -= share;
				f.bond->PointChange(POINT_HP, -share);
				if (Player* bp = Get(f.bond))
				{
					bp->bondTaken += share;
					const int64_t step = std::max<int64_t>(1, int64_t(f.bond->GetMaxHP()) * 5 / 100);
					while (bp->bondTaken >= step)
					{
						bp->bondTaken -= step;
						bp->bondStacks = uint8_t(MIN(5, bp->bondStacks + 1));
					}
					const int32_t per = Lerp(OathGrace[ShieldBond].lo, OathGrace[ShieldBond].hi, bp->build.OathFeed(ShieldBond));
					const int32_t total = MIN(1500, per * bp->bondStacks);
					f.bond->RemoveAffect(AFFECT_EMBLEM_BOND);
					f.bond->AddAffect(AFFECT_EMBLEM_BOND, POINT_DEF_GRADE, Scale(f.bond->GetPoint(POINT_DEF_GRADE), total), 0, 6, 0, false);
				}
			}
		}
	}

	Player* p = Get(ch);
	if (!p || p->build.Empty())
		return dam;
	if (IsRealHit(type))
	{
		p->lastHitTaken = now;
		p->everHit = true;
		if (Boss(attacker))
			p->lastBossHitTaken = now;
	}
	// Iron Guard charges from real PvE hits while Güçlü Beden is active.
	if (p->build.core == 3 && IsRealHit(type) && ch->IsAffectFlag(AFF_CHEONGEUN) && p->stacks < Cap(*p, 3))
	{
		++p->stacks;
		SendState(*p);
	}
	// Soul Cage: Karanlık Koruma converts absorbed hits into spirit charge.
	if (p->build.core == 11 && IsRealHit(type) && ch->IsAffectFlag(AFF_MANASHIELD))
	{
		if (++p->stacks >= 5)
		{
			p->stacks = 0;
			p->empoweredUntil = now + 3000;
		}
		SendState(*p);
	}
	int32_t reduction = BulwarkBps(p->build);
	if (p->build.HasOath(Vanguard) && OathKept(*p, Vanguard, now))
		reduction += Lerp(OathGrace[Vanguard].lo, OathGrace[Vanguard].hi, p->build.OathFeed(Vanguard));
	if (reduction)
		dam = ApplyReduction(dam, MIN(reduction, 2500), 1);
	if (p->shieldPool > 0 && !Expired(now, p->shieldExpire))
	{
		const int absorbed = int(std::min<int64_t>(p->shieldPool, dam));
		p->shieldPool -= absorbed;
		dam -= absorbed;
	}
	return dam;
}

// ---------------------------------------------------------------------------------------
bool CEmblemEngine::OathKept(const Player& p, uint8_t oath, uint32_t now) const
{
	LPCHARACTER ch = p.ch;
	if (!ch || !p.build.HasOath(oath))
		return false;
	switch (oath)
	{
		case Harmony: return Expired(now, p.harmony.brokenUntil);
		case Measure: return MeasureKept(ch->GetSP(), ch->GetMaxSP());
		case Road: return p.roadSteps > 0;
		case Insight: return p.insight > 0 && !Expired(now, p.insightExpire);
		case Kinship:
		case ShieldBond: return ch->GetParty() != nullptr;
		case Hour: return p.hourUntil && !Expired(now, p.hourFrom) && !Expired(now, p.hourUntil);
		case Patience: return PatienceReady(p.patience, now);
		case SingleBreath: return SingleBreathKept(p.lastPotion, p.potionUsed, now);
		case Vanguard:
		{
			LPCHARACTER boss = p.lastBossVid ? CHARACTER_MANAGER::instance().Find(p.lastBossVid) : nullptr;
			if (!boss || boss->IsDead() || now - p.lastBossEngage > 5000)
				return false;
			const int mine = DISTANCE_APPROX(boss->GetX() - ch->GetX(), boss->GetY() - ch->GetY());
			LPPARTY party = ch->GetParty();
			if (!party)
				return true;
			struct Closer
			{
				LPCHARACTER ch, boss; int mine; bool closer = false;
				void operator()(LPCHARACTER m)
				{
					if (m != ch && !m->IsDead() && m->GetMapIndex() == ch->GetMapIndex() &&
						DISTANCE_APPROX(boss->GetX() - m->GetX(), boss->GetY() - m->GetY()) < mine)
						closer = true;
				}
			} c{ch, boss, mine};
			party->ForEachOnlineMember(c);
			return !c.closer;
		}
		case Flawless: return FlawlessKept(p.lastHitTaken, p.everHit, now, p.equippedAt);
	}
	return false;
}

void CEmblemEngine::ProcessOaths(Player& p, uint32_t now)
{
	LPCHARACTER ch = p.ch;
	const bool fighting = ch->GetLastAttackTime() && now - ch->GetLastAttackTime() < 5000;
	if (p.build.HasOath(Road))
	{
		const int64_t moved = DISTANCE_APPROX(ch->GetX() - p.roadX, ch->GetY() - p.roadY);
		p.roadX = ch->GetX(); p.roadY = ch->GetY();
		if (fighting && moved < 2000) // teleports and warps never count
		{
			p.roadAccum += moved;
			while (p.roadAccum >= 300 && p.roadSteps < 3)
			{
				p.roadAccum -= 300;
				++p.roadSteps;
			}
			if (p.roadSteps >= 3)
				p.roadAccum = 0;
		}
	}
	// Insight (interim until GFX-04 telegraph IDs): engaging a boss for 5 s without taking its damage.
	if (p.build.HasOath(Insight) && now - p.lastBossEngage < 3000 && now - p.lastBossHitTaken >= 5000 && now - p.insightGain >= 5000)
	{
		p.insight = uint8_t(MIN(3, p.insight + 1));
		p.insightExpire = now + 8000;
		p.insightGain = now;
	}
	if (p.insight && Expired(now, p.insightExpire))
		p.insight = 0;
	// Kinship: share part of the own crit chance with the nearest party member.
	if (p.build.HasOath(Kinship) && ch->GetParty())
	{
		struct Nearest
		{
			LPCHARACTER ch; LPCHARACTER best = nullptr; int dist = 801;
			void operator()(LPCHARACTER m)
			{
				if (m == ch || m->IsDead() || m->GetMapIndex() != ch->GetMapIndex())
					return;
				const int d = DISTANCE_APPROX(m->GetX() - ch->GetX(), m->GetY() - ch->GetY());
				if (d < dist) { dist = d; best = m; }
			}
		} n{ch};
		ch->GetParty()->ForEachOnlineMember(n);
		if (n.best)
		{
			const int share = MAX(1, ch->GetPoint(POINT_CRITICAL_PCT) * Lerp(OathGrace[Kinship].lo, OathGrace[Kinship].hi, p.build.OathFeed(Kinship)) / 10000);
			CAffect* current = n.best->FindAffect(AFFECT_EMBLEM_KINSHIP);
			if (!current || current->lApplyValue != share || current->lDuration <= 1)
			{
				n.best->RemoveAffect(AFFECT_EMBLEM_KINSHIP);
				n.best->AddAffect(AFFECT_EMBLEM_KINSHIP, POINT_CRITICAL_PCT, share, 0, 3, 0, false);
			}
		}
	}
	if (p.build.HasOath(ShieldBond) && p.bondStacks && !ch->FindAffect(AFFECT_EMBLEM_BOND))
		p.bondStacks = 0;
}

void CEmblemEngine::Detonate(Player& p, Field& f, uint32_t now)
{
	LPCHARACTER ch = p.ch;
	const int dam = Scale(Scale(Base(ch, 7), Lerp(CoreDamage[7].lo, CoreDamage[7].hi, CoreFeed(p))), f.gen ? 5000 : 10000);
	const int extra = SupportsFor(p.build, 47).extraTargets;
	ForTargets(ch, f.x, f.y, f.radius ? f.radius : 150, 6 + extra, [&](LPCHARACTER t) {
		if (Hit(ch, t, dam, 7))
			Slow(t, 2);
	});
	Fx(ch, EmblemNet::FxTrap, 0, f.x, f.y, f.radius);
	if (f.gen == 0 && Res(p, 7) == Resonance::Mastery)
	{
		Field child = f; child.gen = 1; child.start = now; child.expire = now + 4000; child.radius = uint16_t(f.radius * 2 / 3);
		p.fields.push_back(child);
	}
}

void CEmblemEngine::ProcessEvent(Player& p, const Event& e)
{
	LPCHARACTER ch = p.ch;
	const uint32_t now = get_dword_time();
	switch (e.kind)
	{
		case EvTempoFourth:
		case EvHunterEcho:
		case EvPhantom:
			if (LPCHARACTER v = Victim(e.vid, ch))
			{
				const uint8_t school = e.kind == EvTempoFourth ? 0 : e.kind == EvHunterEcho ? 6 : 8;
				Hit(ch, v, e.amount, school);
				Fx(ch, e.kind == EvTempoFourth ? EmblemNet::FxTempo : e.kind == EvHunterEcho ? EmblemNet::FxHunter : EmblemNet::FxPhantom, v->GetVID(), v->GetX(), v->GetY(), 0);
			}
			break;
		case EvPhantomDragon:
			ForTargets(ch, e.x, e.y, 300, 8, [&](LPCHARACTER t) { Hit(ch, t, e.amount, 8); });
			Fx(ch, EmblemNet::FxPhantom, 0, e.x, e.y, 300);
			break;
		case EvWindOut:
		case EvWindReturn:
		{
			const bool back = e.kind == EvWindReturn;
			const int dam = Scale(Base(ch, 1), back ? Lerp(5000, 7000, CoreFeed(p)) : Lerp(CoreDamage[1].lo, CoreDamage[1].hi, CoreFeed(p)));
			const Point a{double(e.x), double(e.y)}, b{double(e.x2), double(e.y2)};
			const int extra = SupportsFor(p.build, 2).extraTargets;
			ForTargets(ch, (e.x + e.x2) / 2, (e.y + e.y2) / 2, 450, 8 + extra, [&](LPCHARACTER t) {
				if (SegmentDist(Pos(t), a, b) <= 120)
					Hit(ch, t, dam, 1);
			});
			if (back && SegmentDist(Pos(ch), a, b) <= 150) // caught on the return path
			{
				auto cd = p.cooldownMs.find(2);
				if (cd != p.cooldownMs.end())
					ch->RefundSkillCooldown(2, uint32_t(Scale(cd->second, 4000)));
				Fx(ch, EmblemNet::FxWindRing, ch->GetVID(), ch->GetX(), ch->GetY(), 1);
				if (Res(p, 1) == Resonance::Mastery && e.gen == 0)
				{
					float dx = 0, dy = 0;
					GetDeltaByDegree(ch->GetRotation() + 180.0f, 600.0f, &dx, &dy);
					Event out; out.at = now + 200; out.kind = EvWindOut; out.x = ch->GetX(); out.y = ch->GetY();
					out.x2 = ch->GetX() + int32_t(dx); out.y2 = ch->GetY() + int32_t(dy); out.gen = 1;
					Event ret = out; ret.at = now + 900; ret.kind = EvWindReturn;
					p.events.push_back(out);
					p.events.push_back(ret);
				}
			}
			break;
		}
	}
}

void CEmblemEngine::ProcessFields(Player& p, uint32_t now)
{
	LPCHARACTER ch = p.ch;
	if (p.build.core < 0)
		return;
	const uint8_t school = uint8_t(p.build.core);
	const uint8_t feed = CoreFeed(p);

	// Marks: Debt repayment / transfer, expiry of everything else. Settlements run after the
	// scan because repayments add new marks (an insert may rehash the map).
	std::vector<std::pair<uint32_t, Mark>> settle;
	for (auto it = p.marks.begin(); it != p.marks.end();)
	{
		LPCHARACTER v = Victim(it->first, ch);
		if (school == 9 && (!v || Expired(now, it->second.expire)))
		{
			settle.emplace_back(it->first, it->second);
			it = p.marks.erase(it);
			continue;
		}
		if (!v || Expired(now, it->second.expire))
			it = p.marks.erase(it);
		else
			++it;
	}
	for (const auto& entry : settle)
	{
		const uint32_t vid = entry.first;
		const Mark& m = entry.second;
		LPCHARACTER v = Victim(vid, ch);
		{
			if (v && m.recorded > 0)
			{
				Hit(ch, v, Scale(int32_t(std::min<int64_t>(INT_MAX, m.recorded)), Lerp(CoreDamage[9].lo, CoreDamage[9].hi, feed)), 9);
				Fx(ch, EmblemNet::FxDebt, v->GetVID(), v->GetX(), v->GetY(), 1);
				if (Res(p, 9) == Resonance::Mastery && m.gen == 0)
				{
					int added = 0;
					ForTargets(ch, v->GetX(), v->GetY(), 300, 6, [&](LPCHARACTER t) {
						if (added < 3 && t != v && !p.marks.count(t->GetVID())) { Mark n; n.expire = now + 6000; n.gen = 1; p.marks[t->GetVID()] = n; ++added; }
					});
				}
			}
			else if (!v && m.gen == 0 && !Expired(now, m.expire))
			{
				// The marked target died: the seal moves once to the nearest unmarked enemy, record reset.
				LPCHARACTER dead = CHARACTER_MANAGER::instance().Find(vid);
				const int32_t cx = dead ? dead->GetX() : ch->GetX(), cy = dead ? dead->GetY() : ch->GetY();
				bool moved = false;
				ForTargets(ch, cx, cy, 500, 4, [&](LPCHARACTER t) {
					if (!moved && !p.marks.count(t->GetVID())) { Mark n; n.expire = m.expire; n.gen = 1; p.marks[t->GetVID()] = n; moved = true; }
				});
			}
		}
	}

	// Charm Web field ticks every 500 ms.
	if (school == 13 && Expired(now, p.nextTick))
	{
		p.nextTick = now + 500;
		std::vector<LPCHARACTER> charmed;
		for (auto& m : p.marks)
			if (LPCHARACTER v = Victim(m.first, ch))
				charmed.push_back(v);
		const int link = Scale(400, 10000 + SupportsFor(p.build, 91).radiusBps);
		auto linked = [&](LPCHARACTER a, LPCHARACTER b) { return DISTANCE_APPROX(a->GetX() - b->GetX(), a->GetY() - b->GetY()) <= link; };
		std::vector<LPCHARACTER> net;
		for (LPCHARACTER c : charmed)
			if (net.empty() || std::all_of(net.begin(), net.end(), [&](LPCHARACTER n) { return linked(n, c); }))
				net.push_back(c);
		if (net.size() >= 3)
		{
			const bool square = Res(p, 13) == Resonance::Mastery && net.size() >= 4;
			const int dam = Scale(Scale(Base(ch, 13), Lerp(CoreDamage[13].lo, CoreDamage[13].hi, feed)), square ? 15000 : 10000);
			const Point a = Pos(net[0]), b = Pos(net[1]), c = Pos(net[2]), d = square ? Pos(net[3]) : c;
			const int32_t cx = int32_t((a.x + b.x + c.x + d.x) / 4), cy = int32_t((a.y + b.y + c.y + d.y) / 4);
			ForTargets(ch, cx, cy, link + 100, 12, [&](LPCHARACTER t) {
				const Point q = Pos(t);
				if (InTriangle(q, a, b, c) || (square && InTriangle(q, a, c, d)))
					Hit(ch, t, dam, 13);
			});
			Fx(ch, EmblemNet::FxCharm, 0, cx, cy, uint16_t(link));
		}
	}

	// Hunter: Odak builds while standing still, halves on movement.
	if (school == 6)
	{
		const int moved = DISTANCE_APPROX(ch->GetX() - p.lastX, ch->GetY() - p.lastY);
		p.lastX = ch->GetX(); p.lastY = ch->GetY();
		const bool fighting = ch->GetLastAttackTime() && now - ch->GetLastAttackTime() < 5000;
		if (moved > 30)
			p.stacks = uint8_t(p.stacks / 2);
		else if (fighting && now - p.lastFocus >= 500 && p.stacks < Cap(p, 6))
		{
			++p.stacks;
			p.lastFocus = now;
		}
	}
	if (school == 0 && p.stacks && Expired(now, p.stacksExpire))
		p.stacks = 0;

	std::vector<Field> burst;
	for (auto it = p.fields.begin(); it != p.fields.end();)
	{
		Field& f = *it;
		if (Expired(now, f.expire))
		{
			it = p.fields.erase(it);
			continue;
		}
		if (f.kind == FieldTrap)
		{
			bool armed = false;
			ForTargets(ch, f.x, f.y, 120, 1, [&](LPCHARACTER) { armed = true; });
			if (armed)
			{
				burst.push_back(f);
				it = p.fields.erase(it);
				continue;
			}
		}
		else if (f.kind == FieldEmber && Expired(now, f.nextTick))
		{
			f.nextTick = now + 500;
			const int dam = Scale(Base(ch, 10), Lerp(CoreDamage[10].lo, CoreDamage[10].hi, feed));
			ForTargets(ch, f.x, f.y, f.radius, 12, [&](LPCHARACTER t) { Hit(ch, t, dam, 10); });
		}
		else if (f.kind == FieldSpirit && Expired(now, f.nextTick))
		{
			f.nextTick = now + 1000;
			const bool empowered = !Expired(now, p.empoweredUntil);
			const int dam = Scale(Scale(Base(ch, 11), Lerp(CoreDamage[11].lo, CoreDamage[11].hi, feed)), empowered ? 20000 : 10000);
			LPCHARACTER first = nullptr;
			ForTargets(ch, ch->GetX(), ch->GetY(), f.radius, 1, [&](LPCHARACTER t) { if (Hit(ch, t, dam, 11)) first = t; });
			if (first)
			{
				Fx(ch, EmblemNet::FxSpirit, first->GetVID(), first->GetX(), first->GetY(), 0);
				if (empowered && Res(p, 11) == Resonance::Mastery)
					ForTargets(ch, first->GetX(), first->GetY(), 200, 2, [&](LPCHARACTER t) { if (t != first) Hit(ch, t, dam, 11); });
			}
		}
		++it;
	}
	for (Field& f : burst)
		Detonate(p, f, now);
}

bool CEmblemEngine::CompanionActive(LPCHARACTER ch, int8_t role)
{
	if (!ch || !ch->IsPC() || !ch->GetPetSystem() || ch->GetPetSystem()->CountSummoned() == 0)
		return false;
	auto it = m_players.find(ch->GetPlayerID());
	return it != m_players.end() && it->second.build.companion == role;
}

int CEmblemEngine::LootRange(LPCHARACTER ch)
{
	if (!CompanionActive(ch, Collector))
		return BaseLootRange;
	return CollectorLootRange(m_players[ch->GetPlayerID()].build.companionFeed);
}

void CEmblemEngine::OnStageCleared(LPCHARACTER ch, bool inTime)
{
	Player* p = Get(ch);
	if (!p || !inTime || !p->build.HasOath(Hour))
		return;
	const uint32_t now = get_dword_time();
	p->hourFrom = now + HourDelayMs;
	p->hourUntil = now + HourDelayMs + HourWindowMs;
	ch->ChatPacket(CHAT_TYPE_INFO, "Saat Yemini tutuldu: siradaki asamanin ilk 20 saniyesinde hasarin artti.");
	SendState(*p, true);
}

void CEmblemEngine::ProcessCompanion(Player& p, uint32_t now)
{
	LPCHARACTER ch = p.ch;
	if (p.build.companion < 0 || !CompanionActive(ch, p.build.companion))
		return;
	if (p.build.companion == Explorer && Expired(now, p.explorerNext))
	{
		// Kâşif: the pet scouts the nearest metin stone or boss around and tells its direction.
		p.explorerNext = now + ExplorerIntervalMs;
		struct Scout
		{
			LPCHARACTER ch; LPCHARACTER best = nullptr; int64_t bestD2 = int64_t(ExplorerRange) * ExplorerRange;
			void operator()(LPENTITY ent)
			{
				if (!ent->IsType(ENTITY_CHARACTER))
					return;
				LPCHARACTER v = static_cast<LPCHARACTER>(ent);
				if (v->IsPC() || v->IsDead() || !(v->IsStone() || v->GetMobRank() >= MOB_RANK_BOSS))
					return;
				const int64_t dx = int64_t(v->GetX()) - ch->GetX(), dy = int64_t(v->GetY()) - ch->GetY(), d2 = dx * dx + dy * dy;
				if (d2 < bestD2) { bestD2 = d2; best = v; }
			}
		} scout{ch};
		if (ch->GetSectree())
			ch->GetSectree()->ForEachAround(scout);
		if (scout.best)
		{
			const double dx = double(scout.best->GetX()) - ch->GetX(), dy = double(scout.best->GetY()) - ch->GetY();
			ch->ChatPacket(CHAT_TYPE_INFO, "Kasif: %s yonunde yaklasik %d m uzakta bir %s var.", Compass(dx, dy),
				int(std::sqrt(dx * dx + dy * dy) / 100.0), scout.best->IsStone() ? "metin tasi" : "boss");
			Fx(ch, EmblemNet::FxCharm, scout.best->GetVID(), scout.best->GetX(), scout.best->GetY(), 0);
		}
	}
	if (p.build.companion == Guardian && Expired(now, p.companionNext))
	{
		// Muhafız: a small owner shield every 10 s (shares the engine shield pool, capped at half max HP).
		p.companionNext = now + GuardianIntervalMs;
		const int64_t add = std::max<int64_t>(1, int64_t(ch->GetMaxHP()) * GuardianShieldBps(p.build.companionFeed) / 10000);
		p.shieldPool = std::min<int64_t>(int64_t(ch->GetMaxHP()) / 2, p.shieldPool + add);
		p.shieldExpire = now + GuardianIntervalMs;
		Fx(ch, EmblemNet::FxCurrent, ch->GetVID(), ch->GetX(), ch->GetY(), 1);
	}
	else if (p.build.companion == Hunter && Expired(now, p.companionNext))
	{
		// Avcı: the pet strikes the owner's selected PvE target while the owner is fighting it.
		p.companionNext = now + HunterIntervalMs;
		LPCHARACTER target = ch->GetTarget();
		const bool fighting = ch->GetLastAttackTime() && now - ch->GetLastAttackTime() < 5000;
		if (fighting && target && !target->IsPC() && !target->IsDead() && target->GetMapIndex() == ch->GetMapIndex() &&
			DISTANCE_APPROX(target->GetX() - ch->GetX(), target->GetY() - ch->GetY()) <= 1500)
		{
			Hit(ch, target, Scale(ch->GetPoint(POINT_ATT_GRADE), HunterDamageBps(p.build.companionFeed)), SchoolCount);
			Fx(ch, EmblemNet::FxSpirit, target->GetVID(), target->GetX(), target->GetY(), 0);
		}
	}
}

void CEmblemEngine::Pulse()
{
	const uint32_t now = get_dword_time();
	std::vector<uint32_t> pids;
	pids.reserve(m_players.size());
	for (const auto& kv : m_players)
		if (kv.second.ch && !kv.second.build.Empty())
			pids.push_back(kv.first);
	for (uint32_t pid : pids)
	{
		auto it = m_players.find(pid);
		if (it == m_players.end() || !it->second.ch)
			continue;
		Player& p = it->second;
		LPCHARACTER ch = p.ch;
		if (ch->IsDead() || !ch->GetDesc())
			continue;
		// Due events are taken out first: processing may queue new ones (6-piece rethrow).
		std::vector<Event> due;
		for (auto e = p.events.begin(); e != p.events.end();)
			if (Expired(now, e->at)) { due.push_back(*e); e = p.events.erase(e); }
			else ++e;
		for (const Event& e : due)
			ProcessEvent(p, e);
		ProcessFields(p, now);
		ProcessOaths(p, now);
		ProcessCompanion(p, now);
		for (auto l = p.links.begin(); l != p.links.end();)
			if (Expired(now, l->second)) l = p.links.erase(l); else ++l;
		if (p.shieldPool && Expired(now, p.shieldExpire))
			p.shieldPool = 0;
		SendState(p);
	}
}
#endif
