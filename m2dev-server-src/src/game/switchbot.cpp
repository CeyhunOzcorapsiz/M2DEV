#include "stdafx.h"
#include "switchbot.h"

#ifdef ENABLE_SERVER_SWITCHBOT
#include "char.h"
#include "item.h"
#include "item_manager.h"
#include "desc.h"
#include "event.h"
#include "config.h"

#ifdef ENABLE_BATTLE_PASS
#include "battle_pass.h"
#endif

EVENTFUNC(switchbot_event)
{
	char_event_info* info = dynamic_cast<char_event_info*>(event->info);
	if (!info)
		return 0;

	LPCHARACTER ch = info->ch;
	if (!ch)
		return 0;

	ch->Switchbot_Tick();

	if (!ch->Switchbot_HasActiveSlots())
	{
		ch->m_pkSwitchbotEvent = NULL;
		return 0;
	}

	return PASSES_PER_SEC(1) / 4; // 250ms per tick
}

bool CheckSwitchbotMatch(CItem* pkItem, const TSwitchbotAttrConfig req[SWITCHBOT_ATTR_COUNT])
{
	if (!pkItem)
		return false;

	bool hasAnyReq = false;

	for (int r = 0; r < SWITCHBOT_ATTR_COUNT; ++r)
	{
		uint8_t reqType = req[r].bType;
		if (reqType == 0)
			continue;

		hasAnyReq = true;
		int16_t reqVal = req[r].sValue;
		bool found = false;

		for (int i = 0; i < SWITCHBOT_ATTR_COUNT; ++i)
		{
			const TPlayerItemAttribute& attr = pkItem->GetAttribute(i);
			if (attr.bType == reqType && attr.sValue >= reqVal)
			{
				found = true;
				break;
			}
		}

		if (!found)
			return false;
	}

	return hasAnyReq;
}

CItem* FindValidSwitcher(CHARACTER* ch, CItem* pkTarget)
{
	if (!ch || !pkTarget)
		return NULL;

	// Check standard switcher first (71084)
	LPITEM pkSwitcher = ch->FindSpecifyItem(71084);
	if (pkSwitcher && pkSwitcher->GetCount() > 0)
		return pkSwitcher;

	// Check event switcher (71052)
	pkSwitcher = ch->FindSpecifyItem(71052);
	if (pkSwitcher && pkSwitcher->GetCount() > 0)
		return pkSwitcher;

	// Check green switcher for lv <= 40 items (76014)
	if (pkTarget->GetLimitValue(0) <= 40)
	{
		pkSwitcher = ch->FindSpecifyItem(76014);
		if (pkSwitcher && pkSwitcher->GetCount() > 0)
			return pkSwitcher;
	}

	return NULL;
}

void CHARACTER::Switchbot_Start(uint8_t slot, const TItemPos& pos, const TSwitchbotAttrConfig attrs[SWITCHBOT_ALTERNATIVE_COUNT][SWITCHBOT_ATTR_COUNT])
{
	if (slot >= SWITCHBOT_SLOT_COUNT)
		return;

	if (!pos.IsValidItemPosition())
		return;

	LPITEM pkItem = GetItem(pos);
	if (!pkItem)
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Eşya bulunamadı."));
		return;
	}

	if (pkItem->isLocked())
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Bu eşya şu anda kilitli."));
		return;
	}

	if (pkItem->IsEquipped())
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Kuşanılmış eşyaya efsun atılamaz."));
		return;
	}

	if (pkItem->GetAttributeCount() < 1)
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Bu eşyada efsun bulunmuyor."));
		return;
	}

	if (pkItem->GetAttributeSetIndex() == -1)
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Bu eşyaya efsun atılamaz."));
		return;
	}

	// Check if this item is already active in another slot
	if (Switchbot_IsItemActive(pkItem))
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Bu eşya zaten başka bir slotta çalışıyor."));
		return;
	}

	// Validate criteria: at least one attribute must be set
	bool hasCriteria = false;
	for (int a = 0; a < SWITCHBOT_ALTERNATIVE_COUNT; ++a)
	{
		for (int r = 0; r < SWITCHBOT_ATTR_COUNT; ++r)
		{
			if (attrs[a][r].bType != 0)
			{
				hasCriteria = true;
				break;
			}
		}
		if (hasCriteria)
			break;
	}

	if (!hasCriteria)
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Lütfen en az bir efsun seçin."));
		return;
	}

	// Check switcher availability
	LPITEM pkSwitcher = FindValidSwitcher(this, pkItem);
	if (!pkSwitcher)
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Envanterinizde efsun nesnesi bulunamadı."));
		return;
	}

	// If slot was already running another item, stop it first
	if (m_aSwitchbotSlots[slot].active)
	{
		Switchbot_Stop(slot, SWITCHBOT_STOP_REASON_MANUAL);
	}

	// Lock item
	pkItem->Lock(true);

	// Setup slot
	m_aSwitchbotSlots[slot].active = true;
	m_aSwitchbotSlots[slot].item_pos = pos;
	m_aSwitchbotSlots[slot].item_id = pkItem->GetID();
	m_aSwitchbotSlots[slot].switch_count = 0;
	memcpy(m_aSwitchbotSlots[slot].alternatives, attrs, sizeof(m_aSwitchbotSlots[slot].alternatives));

	// Send initial status
	Switchbot_SendUpdate(slot, 1, 0, 0, pkItem);

	// Check if already matches
	if (CheckSwitchbotMatch(pkItem, m_aSwitchbotSlots[slot].alternatives[0]) ||
		CheckSwitchbotMatch(pkItem, m_aSwitchbotSlots[slot].alternatives[1]))
	{
		Switchbot_Stop(slot, SWITCHBOT_STOP_REASON_SUCCESS);
		return;
	}

	// Start timer if not running
	if (!m_pkSwitchbotEvent)
	{
		char_event_info* info = AllocEventInfo<char_event_info>();
		info->ch = this;
		m_pkSwitchbotEvent = event_create(switchbot_event, info, PASSES_PER_SEC(1) / 4);
	}

	ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Efsun botu [%d. slot] başlatıldı."), slot + 1);
}

void CHARACTER::Switchbot_Stop(uint8_t slot, uint8_t reason)
{
	if (slot >= SWITCHBOT_SLOT_COUNT)
		return;

	if (!m_aSwitchbotSlots[slot].active)
		return;

	LPITEM pkItem = GetItem(m_aSwitchbotSlots[slot].item_pos);
	if (pkItem && pkItem->GetID() == m_aSwitchbotSlots[slot].item_id)
	{
		pkItem->Lock(false);
		pkItem->UpdatePacket();
	}

	m_aSwitchbotSlots[slot].active = false;

	Switchbot_SendUpdate(slot, 0, reason, m_aSwitchbotSlots[slot].switch_count, pkItem);

	if (reason == SWITCHBOT_STOP_REASON_SUCCESS)
	{
		ChatPacket(CHAT_TYPE_NOTICE, LC_TEXT("Switchbot [%d. slot]: Hedef efsunlar başarıyla yakalandı!"), slot + 1);
	}
	else if (reason == SWITCHBOT_STOP_REASON_NO_SWITCHERS)
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Switchbot [%d. slot]: Efsun nesnesi bitti."), slot + 1);
	}
	else if (reason == SWITCHBOT_STOP_REASON_INVALID_ITEM)
	{
		ChatPacket(CHAT_TYPE_INFO, LC_TEXT("Switchbot [%d. slot]: Eşya artık mevcut değil."), slot + 1);
	}

	if (!Switchbot_HasActiveSlots() && m_pkSwitchbotEvent)
	{
		event_cancel(&m_pkSwitchbotEvent);
	}
}

void CHARACTER::Switchbot_Tick()
{
	for (uint8_t slot = 0; slot < SWITCHBOT_SLOT_COUNT; ++slot)
	{
		if (!m_aSwitchbotSlots[slot].active)
			continue;

		LPITEM pkItem = GetItem(m_aSwitchbotSlots[slot].item_pos);
		if (!pkItem || pkItem->GetID() != m_aSwitchbotSlots[slot].item_id)
		{
			Switchbot_Stop(slot, SWITCHBOT_STOP_REASON_INVALID_ITEM);
			continue;
		}

		// Find switcher
		LPITEM pkSwitcher = FindValidSwitcher(this, pkItem);
		if (!pkSwitcher)
		{
			Switchbot_Stop(slot, SWITCHBOT_STOP_REASON_NO_SWITCHERS);
			continue;
		}

		// Consume 1 switcher
		pkSwitcher->SetCount(pkSwitcher->GetCount() - 1);

		// Switch attributes
		pkItem->ChangeAttribute();
		m_aSwitchbotSlots[slot].switch_count++;

#ifdef ENABLE_BATTLE_PASS
		CBattlePassManager::instance().TriggerProgress(this, BP_MISSION_SWITCH);
#endif

		// Check match
		if (CheckSwitchbotMatch(pkItem, m_aSwitchbotSlots[slot].alternatives[0]) ||
			CheckSwitchbotMatch(pkItem, m_aSwitchbotSlots[slot].alternatives[1]))
		{
			pkItem->UpdatePacket();
			Switchbot_Stop(slot, SWITCHBOT_STOP_REASON_SUCCESS);
			continue;
		}

		// Send UI update every switch
		Switchbot_SendUpdate(slot, 1, 0, m_aSwitchbotSlots[slot].switch_count, pkItem);
	}
}

void CHARACTER::Switchbot_ClearAll()
{
	for (uint8_t slot = 0; slot < SWITCHBOT_SLOT_COUNT; ++slot)
	{
		if (m_aSwitchbotSlots[slot].active)
		{
			LPITEM pkItem = GetItem(m_aSwitchbotSlots[slot].item_pos);
			if (pkItem && pkItem->GetID() == m_aSwitchbotSlots[slot].item_id)
			{
				pkItem->Lock(false);
			}
			m_aSwitchbotSlots[slot].Reset();
		}
	}

	if (m_pkSwitchbotEvent)
	{
		event_cancel(&m_pkSwitchbotEvent);
	}
}

bool CHARACTER::Switchbot_IsItemActive(LPITEM pkItem) const
{
	if (!pkItem)
		return false;

	for (uint8_t slot = 0; slot < SWITCHBOT_SLOT_COUNT; ++slot)
	{
		if (m_aSwitchbotSlots[slot].active && m_aSwitchbotSlots[slot].item_id == pkItem->GetID())
			return true;
	}
	return false;
}

bool CHARACTER::Switchbot_HasActiveSlots() const
{
	for (uint8_t slot = 0; slot < SWITCHBOT_SLOT_COUNT; ++slot)
	{
		if (m_aSwitchbotSlots[slot].active)
			return true;
	}
	return false;
}

void CHARACTER::Switchbot_SendUpdate(uint8_t slot, uint8_t active, uint8_t reason, uint32_t switch_count, LPITEM pkItem)
{
	if (!GetDesc())
		return;

	TPacketGCSwitchbot pack;
	memset(&pack, 0, sizeof(pack));
	pack.header = GC::SWITCHBOT;
	pack.length = sizeof(pack);
	pack.subheader = active ? SWITCHBOT_GC_SUBHEADER_UPDATE : SWITCHBOT_GC_SUBHEADER_STOP;
	pack.slot_index = slot;
	pack.active = active;
	pack.reason = reason;
	pack.switch_count = switch_count;

	if (pkItem)
	{
		for (int i = 0; i < SWITCHBOT_ATTR_COUNT; ++i)
		{
			pack.cur_attrs[i] = pkItem->GetAttribute(i);
		}
	}

	GetDesc()->Packet(&pack, sizeof(pack));
}
#endif
