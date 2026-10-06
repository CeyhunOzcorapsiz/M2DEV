#pragma once

#include "stdafx.h"
#include "common/service.h"

#ifdef ENABLE_SERVER_SWITCHBOT
#include "common/length.h"
#include "packet_structs.h"

class CHARACTER;
class CItem;

struct TSwitchbotSlot
{
	bool active;
	TItemPos item_pos;
	DWORD item_id;
	DWORD switch_count;
	TSwitchbotAttrConfig alternatives[SWITCHBOT_ALTERNATIVE_COUNT][SWITCHBOT_ATTR_COUNT];

	TSwitchbotSlot()
	{
		Reset();
	}

	void Reset()
	{
		active = false;
		item_pos = TItemPos(RESERVED_WINDOW, 0);
		item_id = 0;
		switch_count = 0;
		memset(alternatives, 0, sizeof(alternatives));
	}
};

bool CheckSwitchbotMatch(CItem* pkItem, const TSwitchbotAttrConfig req[SWITCHBOT_ATTR_COUNT]);
CItem* FindValidSwitcher(CHARACTER* ch, CItem* pkTarget);
#endif
