#include "StdAfx.h"
#ifdef ENABLE_COMBAT_VFX
#include "CombatVfx.h"
#include "InstanceBase.h"
#include "Locale.h"
#include "PythonNetworkStream.h"
#include "PythonPlayer.h"
#include "PythonCharacterManager.h"
#include "EffectLib/EffectManager.h"
#include "PackLib/PackManager.h"
#include "../../../m2dev-server-src/src/common/skill_marks.h"
#include <array>
#include <string>
#include <unordered_map>

namespace {
struct Profile
{
	bool loaded = false;
	std::array<std::string, 8> base;         // job*2 + group-1
	std::array<std::string, 16> school;
	std::array<std::string, 4> mark;         // SkillMark::Family
	std::string crit;
};
Profile& Data()
{
	static Profile p;
	if (p.loaded)
		return p;
	p.loaded = true;
	char path[256];
	snprintf(path, sizeof(path), "%s/vfx_profile.txt", GetLocalePathCommon());
	TPackFile file;
	if (!CPackManager::Instance().GetFile(path, file))
	{
		TraceError("CombatVfx: %s missing; combat layers stay off", path);
		return p;
	}
	CMemoryTextFileLoader loader;
	loader.Bind(file.size(), file.data());
	CTokenVector tokens;
	for (DWORD i = 0; i < loader.GetLineCount(); ++i)
	{
		if (!loader.SplitLine(i, &tokens, "\t") || tokens.size() < 3 || tokens[0].empty() || tokens[0][0] == '#')
			continue;
		const std::string& layer = tokens[0];
		const int index = atoi(tokens[1].c_str());
		const std::string& effect = tokens[2];
		if (layer == "base" && index >= 0 && index < 8) p.base[index] = effect;
		else if (layer == "school" && index >= 0 && index < 16) p.school[index] = effect;
		else if (layer == "mark" && index >= 0 && index < 4) p.mark[index] = effect;
		else if (layer == "crit") p.crit = effect;
	}
	return p;
}
int g_coreSchool = -1;
uint8_t g_marks[256] = {};
uint32_t g_lastSkill = 0;
DWORD g_lastSkillTime = 0;
DWORD g_windowStart = 0;
int g_windowBursts = 0;
std::unordered_map<DWORD, DWORD> g_lastBurst; // victim VID -> time

void Spawn(const std::string& effect, const D3DXVECTOR3& pos)
{
	if (!effect.empty())
		CEffectManager::Instance().CreateEffect(effect.c_str(), pos, D3DXVECTOR3(0.0f, 0.0f, 0.0f));
}
}

namespace CombatVfx {
void SetCoreSchool(int resourceType) { g_coreSchool = resourceType > 0 && resourceType <= 16 ? resourceType - 1 : -1; }
void SetSkillMarks(uint8_t skill, uint8_t choices) { g_marks[skill] = choices; }
void NoteSkillUse(uint32_t skill) { g_lastSkill = skill; g_lastSkillTime = ELTimer_GetMSec(); }

void OnOwnHit(CInstanceBase* victim, uint8_t damageFlags)
{
	if (!victim)
		return;
	const DWORD now = ELTimer_GetMSec();
	// Budget (K19 §5): bursts per target and per second; layers never stack beyond four.
	DWORD& last = g_lastBurst[victim->GetVirtualID()];
	if (last && now - last < 150)
		return;
	if (now - g_windowStart >= 1000)
	{
		g_windowStart = now;
		g_windowBursts = 0;
		if (g_lastBurst.size() > 256)
			g_lastBurst.clear();
	}
	if (++g_windowBursts > 12)
		return;
	last = now;

	const Profile& p = Data();
	TPixelPosition at;
	victim->NEW_GetPixelPosition(&at);
	const D3DXVECTOR3 pos(at.x, at.y, at.z + 60.0f);

	CInstanceBase* me = CPythonCharacterManager::Instance().GetMainInstancePtr();
	if (me)
	{
		const int job = RaceToJob(me->GetRace());
		const int group = int(CPythonNetworkStream::Instance().GetMainActorSkillGroup());
		if (job >= 0 && job < 4 && group >= 1 && group <= 2)
			Spawn(p.base[job * 2 + group - 1], pos);
	}
	if (g_coreSchool >= 0)
		Spawn(p.school[g_coreSchool], pos);
	// Mark modifier: the dominant family of the marks on the skill cast in the last 1.5 s.
	if (g_lastSkill && g_lastSkill < 256 && now - g_lastSkillTime < 1500)
	{
		int families[4] = {};
		const uint8_t choices = g_marks[g_lastSkill];
		for (uint8_t s = 0; s < SkillMark::Stages; ++s)
			if (const uint8_t c = SkillMark::Get(choices, s))
				++families[SkillMark::FamilyOf(SkillMark::Options[s][c - 1])];
		int best = -1;
		for (int f = 0; f < 4; ++f)
			if (families[f] && (best < 0 || families[f] > families[best]))
				best = f;
		if (best >= 0)
			Spawn(p.mark[best], pos);
	}
	if (damageFlags & CInstanceBase::DAMAGE_CRITICAL)
		Spawn(p.crit, pos);
}
}
#endif
