#include "stdafx.h"

#ifdef ENABLE_BATTLE_PASS

#include "battle_pass.h"
#include "char.h"
#include "item.h"
#include "utils.h"

CBattlePassManager::CBattlePassManager()
{
	Initialize();
}

CBattlePassManager::~CBattlePassManager()
{
	m_vecMissions.clear();
	m_vecTiers.clear();
}

void CBattlePassManager::Initialize()
{
	m_vecMissions.clear();
	m_vecTiers.clear();

	// 7 Core Season Missions
	m_vecMissions.push_back({ 1, BP_MISSION_MONSTER, "Canavar Avcisi", 15000, 5000 });
	m_vecMissions.push_back({ 2, BP_MISSION_STONE, "Metin Tasi Yok Edici", 250, 5000 });
	m_vecMissions.push_back({ 3, BP_MISSION_BOSS, "Patron Avcisi", 35, 5000 });
	m_vecMissions.push_back({ 4, BP_MISSION_DUNGEON, "Zindan Fatihi", 15, 5000 });
	m_vecMissions.push_back({ 5, BP_MISSION_SWITCH, "Efsun Ustasi", 500, 5000 });
	m_vecMissions.push_back({ 6, BP_MISSION_REFINE, "Demirci Ustasi", 30, 5000 });
	m_vecMissions.push_back({ 7, BP_MISSION_BIOLOGIST, "Arastirmaci", 20, 5000 });

	// 20 Tiers (Each tier = 1750 BP EXP)
	struct TTierDef
	{
		DWORD freeVnum; WORD freeCount;
		DWORD premVnum; WORD premCount;
	};

	static const TTierDef s_tiers[20] = {
		{ 71084, 200, 71052, 10 },  // Tier 1: Efsun x200 | Kutsama Kuresi x10
		{ 70024, 25,  71085, 50 },  // Tier 2: Kutsama Kagidi x25 | Efsun Ekleme x50
		{ 50513, 10,  25041, 5 },   // Tier 3: Ruh Tasi x10 | Buyulu Metal x5
		{ 71027, 20,  71028, 20 },  // Tier 4: ET Yasam x20 | ET Saldiri x20
		{ 71095, 5,   70005, 3 },   // Tier 5: Gecit Bileti x5 | EXP Yuzugu x3
		{ 71084, 300, 71035, 5 },   // Tier 6: Efsun x300 | Arastirmaci Ozutu x5
		{ 71001, 1,   25041, 10 },  // Tier 7: Karakter Yuzugu x1 | Buyulu Metal x10
		{ 50513, 15,  71036, 5 },   // Tier 8: Ruh Tasi x15 | Biyolog Sifirlama x5
		{ 71029, 20,  71030, 20 },  // Tier 9: ET Savunma x20 | ET Zeka x20
		{ 72054, 1,   71095, 15 },  // Tier 10: Depo Sandigi x1 | Gecit Bileti x15
		{ 71084, 400, 25041, 15 },  // Tier 11: Efsun x400 | Buyulu Metal x15
		{ 70024, 50,  71052, 25 },  // Tier 12: Kutsama x50 | Kutsama Kuresi x25
		{ 50513, 20,  71035, 10 },  // Tier 13: Ruh Tasi x20 | Arastirmaci Ozutu x10
		{ 71027, 50,  70005, 5 },   // Tier 14: ET Yasam x50 | EXP Yuzugu x5
		{ 71095, 10,  25041, 20 },  // Tier 15: Gecit Bileti x10 | Buyulu Metal x20
		{ 71084, 500, 71085, 100 }, // Tier 16: Efsun x500 | Efsun Ekleme x100
		{ 70024, 100, 71036, 10 },  // Tier 17: Kutsama x100 | Biyolog Sifirlama x10
		{ 50513, 30,  25041, 25 },  // Tier 18: Ruh Tasi x30 | Buyulu Metal x25
		{ 71095, 20,  71052, 50 },  // Tier 19: Gecit Bileti x20 | Kutsama Kuresi x50
		{ 71135, 100, 71144, 1 },   // Tier 20: Ayisigi x100 | Efsanevi Savas Bileti Sandigi x1
	};

	DWORD expAcc = 0;
	for (BYTE i = 0; i < 20; ++i)
	{
		expAcc += 1750;
		m_vecTiers.push_back({
			(BYTE)(i + 1),
			expAcc,
			s_tiers[i].freeVnum, s_tiers[i].freeCount,
			s_tiers[i].premVnum, s_tiers[i].premCount
		});
	}
}

const TBattlePassMission* CBattlePassManager::GetMission(BYTE bId) const
{
	for (const auto& m : m_vecMissions)
	{
		if (m.bId == bId)
			return &m;
	}
	return nullptr;
}

const TBattlePassTier* CBattlePassManager::GetTier(BYTE bTier) const
{
	for (const auto& t : m_vecTiers)
	{
		if (t.bTier == bTier)
			return &t;
	}
	return nullptr;
}

void CBattlePassManager::TriggerProgress(LPCHARACTER ch, BYTE bType, DWORD dwAmount)
{
	if (!ch || !ch->IsPC())
		return;

	for (const auto& m : m_vecMissions)
	{
		if (m.bType != bType)
			continue;

		char flagName[64];
		snprintf(flagName, sizeof(flagName), "bp.m_%d", m.bId);

		int curProg = ch->GetQuestFlag(flagName);
		if ((DWORD)curProg >= m.dwTargetCount)
			continue;

		curProg += dwAmount;
		ch->SetQuestFlag(flagName, curProg);

		if ((DWORD)curProg >= m.dwTargetCount)
		{
			int curExp = ch->GetQuestFlag("bp.exp") + m.dwExpReward;
			ch->SetQuestFlag("bp.exp", curExp);
			ch->ChatPacket(CHAT_TYPE_NOTICE, "[Savas Bileti] '%s' gorevi tamamlandi! +%d BP EXP kazandiniz.", m.strName.c_str(), m.dwExpReward);
			ch->EffectPacket(SE_SUCCESS);

			BYTE maxTierUnlocked = 0;
			for (const auto& t : m_vecTiers)
			{
				if ((DWORD)curExp >= t.dwReqExp)
					maxTierUnlocked = t.bTier;
			}
			ch->SetQuestFlag("bp.tier", maxTierUnlocked);
		}

		SendBattlePassInfo(ch);
	}
}

void CBattlePassManager::SendBattlePassInfo(LPCHARACTER ch)
{
	if (!ch)
		return;

	int curTier = ch->GetQuestFlag("bp.tier");
	int curExp = ch->GetQuestFlag("bp.exp");
	int isPrem = ch->GetQuestFlag("bp.is_premium");
	int maskFree = ch->GetQuestFlag("bp.claim_free");
	int maskPrem = ch->GetQuestFlag("bp.claim_prem");

	// Send Summary
	ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassSummary %d %d %d %d %d", curTier, curExp, isPrem, maskFree, maskPrem);

	// Send Missions Progress
	for (const auto& m : m_vecMissions)
	{
		char flagName[64];
		snprintf(flagName, sizeof(flagName), "bp.m_%d", m.bId);
		int prog = ch->GetQuestFlag(flagName);
		ch->ChatPacket(CHAT_TYPE_COMMAND, "BattlePassMission %d %d %d %d", m.bId, prog, m.dwTargetCount, m.dwExpReward);
	}
}

void CBattlePassManager::ClaimReward(LPCHARACTER ch, BYTE bTier, bool bIsPremium)
{
	if (!ch)
		return;

	const TBattlePassTier* pTier = GetTier(bTier);
	if (!pTier)
		return;

	int curTier = ch->GetQuestFlag("bp.tier");
	if (curTier < bTier)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Bu seviyeye henuz ulasmadiniz!");
		return;
	}

	if (bIsPremium)
	{
		int isPrem = ch->GetQuestFlag("bp.is_premium");
		if (isPrem == 0)
		{
			ch->ChatPacket(CHAT_TYPE_INFO, "Premium Savas Biletiniz aktif degil!");
			return;
		}

		int maskPrem = ch->GetQuestFlag("bp.claim_prem");
		if ((maskPrem & (1 << bTier)) != 0)
		{
			ch->ChatPacket(CHAT_TYPE_INFO, "Bu odulu zaten aldiniz!");
			return;
		}

		#ifdef ENABLE_MAILBOX
		ch->GiveItemOrMail(pTier->dwPremItemVnum, pTier->wPremItemCount, Mailbox::BattlePass);
#else
		ch->AutoGiveItem(pTier->dwPremItemVnum, pTier->wPremItemCount);
#endif
		maskPrem |= (1 << bTier);
		ch->SetQuestFlag("bp.claim_prem", maskPrem);
		ch->ChatPacket(CHAT_TYPE_INFO, "[Savas Bileti] Seviye %d Premium odulunuz verildi!", bTier);
	}
	else
	{
		int maskFree = ch->GetQuestFlag("bp.claim_free");
		if ((maskFree & (1 << bTier)) != 0)
		{
			ch->ChatPacket(CHAT_TYPE_INFO, "Bu odulu zaten aldiniz!");
			return;
		}

		#ifdef ENABLE_MAILBOX
		ch->GiveItemOrMail(pTier->dwFreeItemVnum, pTier->wFreeItemCount, Mailbox::BattlePass);
#else
		ch->AutoGiveItem(pTier->dwFreeItemVnum, pTier->wFreeItemCount);
#endif
		maskFree |= (1 << bTier);
		ch->SetQuestFlag("bp.claim_free", maskFree);
		ch->ChatPacket(CHAT_TYPE_INFO, "[Savas Bileti] Seviye %d Ucretsiz odulunuz verildi!", bTier);
	}

	ch->EffectPacket(SE_SUCCESS);
	SendBattlePassInfo(ch);
}

void CBattlePassManager::ClaimAllRewards(LPCHARACTER ch)
{
	if (!ch)
		return;

	int curTier = ch->GetQuestFlag("bp.tier");
	int isPrem = ch->GetQuestFlag("bp.is_premium");
	int maskFree = ch->GetQuestFlag("bp.claim_free");
	int maskPrem = ch->GetQuestFlag("bp.claim_prem");

	int countClaimed = 0;
	for (BYTE t = 1; t <= (BYTE)curTier && t <= 20; ++t)
	{
		const TBattlePassTier* pTier = GetTier(t);
		if (!pTier)
			continue;

		// Free
		if ((maskFree & (1 << t)) == 0)
		{
			#ifdef ENABLE_MAILBOX
		ch->GiveItemOrMail(pTier->dwFreeItemVnum, pTier->wFreeItemCount, Mailbox::BattlePass);
#else
		ch->AutoGiveItem(pTier->dwFreeItemVnum, pTier->wFreeItemCount);
#endif
			maskFree |= (1 << t);
			countClaimed++;
		}

		// Prem
		if (isPrem && (maskPrem & (1 << t)) == 0)
		{
			#ifdef ENABLE_MAILBOX
		ch->GiveItemOrMail(pTier->dwPremItemVnum, pTier->wPremItemCount, Mailbox::BattlePass);
#else
		ch->AutoGiveItem(pTier->dwPremItemVnum, pTier->wPremItemCount);
#endif
			maskPrem |= (1 << t);
			countClaimed++;
		}
	}

	if (countClaimed > 0)
	{
		ch->SetQuestFlag("bp.claim_free", maskFree);
		ch->SetQuestFlag("bp.claim_prem", maskPrem);
		ch->ChatPacket(CHAT_TYPE_NOTICE, "[Savas Bileti] Toplam %d adet odul envanterinize eklendi!", countClaimed);
		ch->EffectPacket(SE_SUCCESS);
	}
	else
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Alinabilecek yeni bir odul bulunmuyor.");
	}

	SendBattlePassInfo(ch);
}

void CBattlePassManager::ActivatePremium(LPCHARACTER ch)
{
	if (!ch)
		return;

	if (ch->GetQuestFlag("bp.is_premium") == 1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Premium Savas Biletiniz zaten aktif!");
		return;
	}

	// 72055: Premium Savas Bileti
	if (ch->CountSpecifyItem(72055) < 1)
	{
		ch->ChatPacket(CHAT_TYPE_INFO, "Envanterinizde Premium Savas Bileti (72055) bulunmuyor!");
		return;
	}

	ch->RemoveSpecifyItem(72055, 1);
	ch->SetQuestFlag("bp.is_premium", 1);
	ch->ChatPacket(CHAT_TYPE_NOTICE, "[Savas Bileti] Tebrikler! Premium Savas Bileti basariyla aktif edildi!");
	ch->EffectPacket(SE_SUCCESS);
	SendBattlePassInfo(ch);
}

#endif
