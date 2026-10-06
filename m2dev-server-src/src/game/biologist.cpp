#include "stdafx.h"

#ifdef ENABLE_BIOLOGIST_SYSTEM

#include "biologist.h"
#include "char.h"
#include "item.h"
#include "affect.h"
#include "utils.h"

#ifdef ENABLE_BATTLE_PASS
#include "battle_pass.h"
#endif

CBiologistManager::CBiologistManager()
{
	Initialize();
}

CBiologistManager::~CBiologistManager()
{
	m_vecMissions.clear();
}

void CBiologistManager::Initialize()
{
	m_vecMissions.clear();

	// Mission 1: Seviye 30 - Ork Disi (Orc Tooth)
	{
		TBiologistMission m;
		m.bMissionId = 1;
		m.bRequiredLevel = 30;
		m.dwItemVnum = 30006;
		m.wRequiredCount = 10;
		m.dwSoulStoneVnum = 30220;
		m.dwCooldownSec = 600; // 10 min
		m.bBaseChance = 60;
		m.strMissionName = "Ork Disi Arastirmasi";
		m.vecRewards.push_back({ APPLY_MOV_SPEED, 10 });
		m_vecMissions.push_back(m);
	}

	// Mission 2: Seviye 40 - Lanet Kitabi (Curse Book)
	{
		TBiologistMission m;
		m.bMissionId = 2;
		m.bRequiredLevel = 40;
		m.dwItemVnum = 30047;
		m.wRequiredCount = 15;
		m.dwSoulStoneVnum = 30221;
		m.dwCooldownSec = 600;
		m.bBaseChance = 60;
		m.strMissionName = "Lanet Kitabi Arastirmasi";
		m.vecRewards.push_back({ APPLY_ATT_SPEED, 5 });
		m_vecMissions.push_back(m);
	}

	// Mission 3: Seviye 50 - Seytan Hatirasi (Demon's Keepsake)
	{
		TBiologistMission m;
		m.bMissionId = 3;
		m.bRequiredLevel = 50;
		m.dwItemVnum = 30015;
		m.wRequiredCount = 15;
		m.dwSoulStoneVnum = 30222;
		m.dwCooldownSec = 900; // 15 min
		m.bBaseChance = 60;
		m.strMissionName = "Seytan Hatirasi Arastirmasi";
		m.vecRewards.push_back({ APPLY_DEF_GRADE, 60 });
		m_vecMissions.push_back(m);
	}

	// Mission 4: Seviye 60 - Buz Topu (Ice Marble)
	{
		TBiologistMission m;
		m.bMissionId = 4;
		m.bRequiredLevel = 60;
		m.dwItemVnum = 30050;
		m.wRequiredCount = 20;
		m.dwSoulStoneVnum = 30223;
		m.dwCooldownSec = 1200; // 20 min
		m.bBaseChance = 60;
		m.strMissionName = "Buz Topu Arastirmasi";
		m.vecRewards.push_back({ APPLY_ATT_GRADE_BONUS, 50 });
		m_vecMissions.push_back(m);
	}

	// Mission 5: Seviye 70 - Zelkova Dali (Zelkova Branch)
	{
		TBiologistMission m;
		m.bMissionId = 5;
		m.bRequiredLevel = 70;
		m.dwItemVnum = 30165;
		m.wRequiredCount = 25;
		m.dwSoulStoneVnum = 30224;
		m.dwCooldownSec = 1800; // 30 min
		m.bBaseChance = 60;
		m.strMissionName = "Zelkova Dali Arastirmasi";
		m.vecRewards.push_back({ APPLY_MOV_SPEED, 11 });
		m.vecRewards.push_back({ APPLY_NORMAL_HIT_DEFEND_BONUS, 10 });
		m_vecMissions.push_back(m);
	}

	// Mission 6: Seviye 80 - Tugyis Tabelasi (Tugyi's Tablet)
	{
		TBiologistMission m;
		m.bMissionId = 6;
		m.bRequiredLevel = 80;
		m.dwItemVnum = 30166;
		m.wRequiredCount = 30;
		m.dwSoulStoneVnum = 30225;
		m.dwCooldownSec = 1800;
		m.bBaseChance = 60;
		m.strMissionName = "Tugyis Tabelasi Arastirmasi";
		m.vecRewards.push_back({ APPLY_ATT_SPEED, 6 });
		m.vecRewards.push_back({ APPLY_ATT_GRADE_BONUS, 50 });
		m_vecMissions.push_back(m);
	}

	// Mission 7: Seviye 85 - Kirmizi Hayalet Agac Dali (Red Ghost Tree Branch)
	{
		TBiologistMission m;
		m.bMissionId = 7;
		m.bRequiredLevel = 85;
		m.dwItemVnum = 30167;
		m.wRequiredCount = 40;
		m.dwSoulStoneVnum = 30226;
		m.dwCooldownSec = 2400; // 40 min
		m.bBaseChance = 60;
		m.strMissionName = "Kirmizi Dal Arastirmasi";
		m.vecRewards.push_back({ APPLY_RESIST_WARRIOR, 10 });
		m.vecRewards.push_back({ APPLY_RESIST_ASSASSIN, 10 });
		m.vecRewards.push_back({ APPLY_RESIST_SURA, 10 });
		m.vecRewards.push_back({ APPLY_RESIST_SHAMAN, 10 });
		m_vecMissions.push_back(m);
	}

	// Mission 8: Seviye 90 - Liderin Notlari (Leader's Notes)
	{
		TBiologistMission m;
		m.bMissionId = 8;
		m.bRequiredLevel = 90;
		m.dwItemVnum = 30168;
		m.wRequiredCount = 50;
		m.dwSoulStoneVnum = 30227;
		m.dwCooldownSec = 3600; // 1 hour
		m.bBaseChance = 60;
		m.strMissionName = "Liderin Notlari Arastirmasi";
		m.vecRewards.push_back({ APPLY_ATTBONUS_HUMAN, 10 });
		m_vecMissions.push_back(m);
	}

	// Mission 9: Seviye 92 - Kemik Ozutu (Seon-Pyeong - Jewels of Malice)
	{
		TBiologistMission m;
		m.bMissionId = 9;
		m.bRequiredLevel = 92;
		m.dwItemVnum = 30251;
		m.wRequiredCount = 10;
		m.dwSoulStoneVnum = 30228;
		m.dwCooldownSec = 3600;
		m.bBaseChance = 60;
		m.strMissionName = "Kemik Ozutu (Seon-Pyeong)";
		// Choices: 1=HP, 2=DEF, 3=ATT
		m.vecRewards.push_back({ APPLY_MAX_HP, 1000 });
		m.vecChoice2.push_back({ APPLY_DEF_GRADE, 120 });
		m.vecChoice3.push_back({ APPLY_ATT_GRADE_BONUS, 51 });
		m_vecMissions.push_back(m);
	}

	// Mission 10: Seviye 94 - Beran-Setaou Tasi (Seon-Pyeong - Jewels of Wisdom)
	{
		TBiologistMission m;
		m.bMissionId = 10;
		m.bRequiredLevel = 94;
		m.dwItemVnum = 30252;
		m.wRequiredCount = 10;
		m.dwSoulStoneVnum = 30229;
		m.dwCooldownSec = 3600;
		m.bBaseChance = 60;
		m.strMissionName = "Beran-Setaou Tasi (Seon-Pyeong)";
		// Choices: 1=HP, 2=DEF, 3=ATT
		m.vecRewards.push_back({ APPLY_MAX_HP, 1100 });
		m.vecChoice2.push_back({ APPLY_DEF_GRADE, 140 });
		m.vecChoice3.push_back({ APPLY_ATT_GRADE_BONUS, 60 });
		m_vecMissions.push_back(m);
	}

	// Mission 11: Seviye 105 - Kemik Mucevheri (Bone Jewel)
	{
		TBiologistMission m;
		m.bMissionId = 11;
		m.bRequiredLevel = 105;
		m.dwItemVnum = 30253;
		m.wRequiredCount = 10;
		m.dwSoulStoneVnum = 30230;
		m.dwCooldownSec = 3600;
		m.bBaseChance = 60;
		m.strMissionName = "Kemik Mucevheri Arastirmasi";
		m.vecRewards.push_back({ APPLY_ATTBONUS_MONSTER, 10 });
		m_vecMissions.push_back(m);
	}

	// Mission 12: Seviye 120 - Ejderha Kristali (Dragon Crystal)
	{
		TBiologistMission m;
		m.bMissionId = 12;
		m.bRequiredLevel = 120;
		m.dwItemVnum = 30254;
		m.wRequiredCount = 15;
		m.dwSoulStoneVnum = 30231;
		m.dwCooldownSec = 3600;
		m.bBaseChance = 60;
		m.strMissionName = "Ejderha Kristali Arastirmasi";
		m.vecRewards.push_back({ APPLY_MALL_ATTBONUS, 10 });
		m.vecRewards.push_back({ APPLY_MALL_DEFBONUS, 10 });
		m_vecMissions.push_back(m);
	}
}

const TBiologistMission* CBiologistManager::GetMission(BYTE bMissionId) const
{
	for (const auto& m : m_vecMissions)
	{
		if (m.bMissionId == bMissionId)
			return &m;
	}
	return nullptr;
}

void CBiologistManager::SendBiologistInfo(LPCHARACTER ch)
{
	if (!ch)
		return;

	int missionId = ch->GetQuestFlag("biologist.mission");
	if (missionId <= 0)
	{
		missionId = 1;
		ch->SetQuestFlag("biologist.mission", 1);
	}

	if (missionId > (int)GetMaxMission())
	{
		// Completed all missions
		ch->ChatPacket(CHAT_TYPE_COMMAND, "BiologistInfo 999 0 0 0 0 0 0 0 0 0");
		return;
	}

	const TBiologistMission* pMission = GetMission((BYTE)missionId);
	if (!pMission)
		return;

	int curCount = ch->GetQuestFlag("biologist.count");
	int cooldown = ch->GetQuestFlag("biologist.cooldown");
	int elixir = ch->GetQuestFlag("biologist.elixir");
	int soulstone = ch->GetQuestFlag("biologist.soulstone");
	int choice = ch->GetQuestFlag("biologist.choice");

	int remainSec = 0;
	int now = (int)get_global_time();
	if (cooldown > now)
		remainSec = cooldown - now;

	int needChoice = 0;
	if (!pMission->vecChoice2.empty() && soulstone == 1 && choice == 0)
		needChoice = 1;

	ch->ChatPacket(CHAT_TYPE_COMMAND, "BiologistInfo %d %d %d %d %u %u %d %d %d %d",
		pMission->bMissionId,
		curCount,
		pMission->wRequiredCount,
		remainSec,
		pMission->dwItemVnum,
		pMission->dwSoulStoneVnum,
		elixir,
		soulstone,
		needChoice,
		pMission->bRequiredLevel);
}

void CBiologistManager::DeliverItem(LPCHARACTER ch)
{
	if (!ch)
		return;

	if (ch->IsDead() || ch->GetExchange() || ch->GetMyShop() || ch->IsOpenSafebox())
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Ticaret veya pazar acikken teslimat yapamazsiniz.");
		return;
	}

	int missionId = ch->GetQuestFlag("biologist.mission");
	if (missionId <= 0)
	{
		missionId = 1;
		ch->SetQuestFlag("biologist.mission", 1);
	}

	if (missionId > (int)GetMaxMission())
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Tum biyolog gorevlerini zaten tamamladiniz!");
		return;
	}

	const TBiologistMission* pMission = GetMission((BYTE)missionId);
	if (!pMission)
		return;

	if (ch->GetLevel() < pMission->bRequiredLevel)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu gorev icin seviyeniz yetersiz! (Gereken: %d)", pMission->bRequiredLevel);
		return;
	}

	int curCount = ch->GetQuestFlag("biologist.count");
	if (curCount >= pMission->wRequiredCount)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu arastirma tamamlandi! Lutfen Ruh Tasini teslim ediniz.");
		return;
	}

	int cooldown = ch->GetQuestFlag("biologist.cooldown");
	int now = (int)get_global_time();
	if (cooldown > now)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Biyolog henuz yeni bir numune kabul etmiyor. Kalan: %d sn.", cooldown - now);
		return;
	}

	if (ch->CountSpecifyItem(pMission->dwItemVnum) < 1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde gereken arastirma esyasi bulunmuyor!");
		return;
	}

	ch->RemoveSpecifyItem(pMission->dwItemVnum, 1);

	int chance = pMission->bBaseChance;
	int elixir = ch->GetQuestFlag("biologist.elixir");
	if (elixir == 1)
	{
		chance = 90;
		ch->SetQuestFlag("biologist.elixir", 0);
	}

	int roll = number(1, 100);
	if (roll <= chance)
	{
		curCount++;
		ch->SetQuestFlag("biologist.count", curCount);
		ch->ChatPacket(CHAT_TYPE_INFO, "[Biyolog] Numune basariyla incelendi! (%d / %d)", curCount, pMission->wRequiredCount);
		ch->EffectPacket(SE_SUCCESS);

#ifdef ENABLE_BATTLE_PASS
		CBattlePassManager::instance().TriggerProgress(ch, BP_MISSION_BIOLOGIST);
#endif

		if (curCount >= pMission->wRequiredCount)
		{
			if (pMission->dwSoulStoneVnum > 0)
			{
				ch->SetQuestFlag("biologist.soulstone", 1);
				ch->ChatPacket(CHAT_TYPE_NOTICE, "[Biyolog] Tebrikler! Tum numuneleri verdiniz, simdi Ruh Tasini teslim ediniz.");
			}
			else
			{
				ApplyReward(ch, pMission->vecRewards);
				ch->SetQuestFlag("biologist.mission", missionId + 1);
				ch->SetQuestFlag("biologist.count", 0);
				ch->SetQuestFlag("biologist.cooldown", 0);
				ch->SetQuestFlag("biologist.soulstone", 0);
				ch->ChatPacket(CHAT_TYPE_NOTICE, "[Biyolog] %s basariyla tamamlandi!", pMission->strMissionName.c_str());
			}
		}
		else
		{
			ch->SetQuestFlag("biologist.cooldown", now + pMission->dwCooldownSec);
		}
	}
	else
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "[Biyolog] Numune hasarli veya kalitesiz cikti, kabul edilmedi!");
		ch->EffectPacket(SE_FAIL);
		ch->SetQuestFlag("biologist.cooldown", now + (pMission->dwCooldownSec / 2));
	}

	SendBiologistInfo(ch);
}

void CBiologistManager::DeliverSoulStone(LPCHARACTER ch)
{
	if (!ch)
		return;

	if (ch->IsDead() || ch->GetExchange() || ch->GetMyShop() || ch->IsOpenSafebox())
		return;

	int missionId = ch->GetQuestFlag("biologist.mission");
	const TBiologistMission* pMission = GetMission((BYTE)missionId);
	if (!pMission || pMission->dwSoulStoneVnum == 0)
		return;

	int soulstone = ch->GetQuestFlag("biologist.soulstone");
	if (soulstone != 1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Henuz numune asamasini tamamlamadiniz!");
		return;
	}

	int choice = ch->GetQuestFlag("biologist.choice");
	if (!pMission->vecChoice2.empty() && choice == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Lutfen once almak istediginiz kalici odulu seciniz!");
		return;
	}

	if (ch->CountSpecifyItem(pMission->dwSoulStoneVnum) < 1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde gereken Ruh Tasi bulunmuyor!");
		return;
	}

	ch->RemoveSpecifyItem(pMission->dwSoulStoneVnum, 1);
	ch->EffectPacket(SE_SUCCESS);

	// Apply choice reward or standard reward
	if (choice == 2 && !pMission->vecChoice2.empty())
		ApplyReward(ch, pMission->vecChoice2);
	else if (choice == 3 && !pMission->vecChoice3.empty())
		ApplyReward(ch, pMission->vecChoice3);
	else
		ApplyReward(ch, pMission->vecRewards);

	ch->SetQuestFlag("biologist.mission", missionId + 1);
	ch->SetQuestFlag("biologist.count", 0);
	ch->SetQuestFlag("biologist.cooldown", 0);
	ch->SetQuestFlag("biologist.soulstone", 0);
	ch->SetQuestFlag("biologist.choice", 0);

	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Biyolog] %s basariyla tamamlandi! Kalici ozellikleriniz uygulandi.", pMission->strMissionName.c_str());
	SendBiologistInfo(ch);
}

void CBiologistManager::UseElixir(LPCHARACTER ch)
{
	if (!ch)
		return;

	if (ch->GetQuestFlag("biologist.elixir") == 1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "[Biyolog] Arastirmacinin Ozutu zaten aktif!");
		return;
	}

	// 71035: Arastirmacinin Ozutu
	if (ch->CountSpecifyItem(71035) < 1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde Arastirmacinin Ozutu (71035) yok!");
		return;
	}

	ch->RemoveSpecifyItem(71035, 1);
	ch->SetQuestFlag("biologist.elixir", 1);
	ch->ChatPacket(CHAT_TYPE_INFO, "[Biyolog] Arastirmacinin Ozutu aktif edildi! Sonraki teslimat basari sansi %90!");
	SendBiologistInfo(ch);
}

void CBiologistManager::ResetCooldown(LPCHARACTER ch)
{
	if (!ch)
		return;

	int cooldown = ch->GetQuestFlag("biologist.cooldown");
	int now = (int)get_global_time();
	if (cooldown <= now)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "[Biyolog] Bekleme suresi zaten bulunmuyor, hemen teslim edebilirsiniz!");
		return;
	}

	// 71036 (Biyolog Suresi Sifirlama) or 72343 (Zaman Sarmali)
	DWORD resetVnum = 0;
	if (ch->CountSpecifyItem(71036) > 0)
		resetVnum = 71036;
	else if (ch->CountSpecifyItem(72343) > 0)
		resetVnum = 72343;

	if (resetVnum == 0)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde Biyolog Sure Sifirlama iksiri yok!");
		return;
	}

	ch->RemoveSpecifyItem(resetVnum, 1);
	ch->SetQuestFlag("biologist.cooldown", 0);
	ch->ChatPacket(CHAT_TYPE_INFO, "[Biyolog] Bekleme suresi sifirlandi! Hemen teslim edebilirsiniz.");
	SendBiologistInfo(ch);
}

void CBiologistManager::SelectReward(LPCHARACTER ch, BYTE bChoiceIndex)
{
	if (!ch)
		return;

	if (bChoiceIndex < 1 || bChoiceIndex > 3)
		return;

	ch->SetQuestFlag("biologist.choice", bChoiceIndex);
	ch->ChatPacket(CHAT_TYPE_INFO, "[Biyolog] %d. odul secenegi kaydedildi. Ruh Tasini verdiginizde bu bonus eklenecektir.", bChoiceIndex);
	SendBiologistInfo(ch);
}

void CBiologistManager::ApplyReward(LPCHARACTER ch, const std::vector<TBiologistReward>& rewards)
{
	if (!ch)
		return;

	for (const auto& r : rewards)
	{
		// 60 years permanent affect
		ch->AddAffect(AFFECT_COLLECT, r.bApplyType, r.lValue, 0, 60 * 60 * 24 * 365 * 60, 0, false);
	}
	ch->ComputePoints();
}

#endif
