#include "stdafx.h"
#ifdef ENABLE_BASE_LOOT
#include "char.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "utils.h"
#ifdef ENABLE_EMBLEM_V2
#include "emblem_engine.h"
#endif
// K18 (Revizyon 10): looting is a base feature, not a pet item. A freshly created drop whose
// owner is this character goes straight into the bag when it is a material or a seal; anything
// else, a full bag or a far-away owner keeps the classic ground drop with ownership.
bool CHARACTER::BaseLootItem(LPITEM item, LPCHARACTER victim)
{
#ifdef ENABLE_EMBLEM_V2
	const int range = CEmblemEngine::instance().LootRange(this); // K11 Toplayıcı extends the range
#else
	const int range = 3000;
#endif
	if (!item || item->GetOwner() || item->GetSectree() || !IsPC() || IsDead() || !GetDesc() || !victim ||
		GetMapIndex() != victim->GetMapIndex() || DISTANCE_APPROX(GetX() - victim->GetX(), GetY() - victim->GetY()) > range)
		return false;
	const bool material = item->GetType() == ITEM_MATERIAL;
#ifdef ENABLE_SEAL_VAULT
	const bool seal = item->IsSeal();
#else
	const bool seal = false;
#endif
	if (!material && !seal)
		return false;
	if (seal)
	{
		AutoGiveItem(item, true); // vault first, then bag (K20)
		return true;
	}
	if (item->IsStackable() && !IS_SET(item->GetAntiFlag(), ITEM_ANTIFLAG_STACK))
	{
		BYTE count = BYTE(item->GetCount());
		for (int i = 0; i < INVENTORY_MAX_NUM && count; ++i)
		{
			LPITEM stack = GetInventoryItem(i);
			if (!stack || stack == item || stack->GetVnum() != item->GetVnum() || stack->GetCount() >= ITEM_MAX_COUNT || stack->isLocked())
				continue;
			int j = 0;
			for (; j < ITEM_SOCKET_MAX_NUM; ++j)
				if (stack->GetSocket(j) != item->GetSocket(j))
					break;
			if (j != ITEM_SOCKET_MAX_NUM)
				continue;
			const BYTE add = BYTE(MIN(int(ITEM_MAX_COUNT) - int(stack->GetCount()), int(count)));
			stack->SetCount(stack->GetCount() + add);
			count = BYTE(count - add);
		}
		if (!count)
		{
			ItemGetPacket(item->GetVnum(), item->GetCount());
			LogManager::instance().ItemLog(this, item, "BASE_LOOT_STACK", item->GetName());
			M2_DESTROY_ITEM(item);
#ifdef ENABLE_CONTRACTS
			ContractProgress(Contract::PickMaterials, 1);
#endif
			return true;
		}
		item->SetCount(count);
	}
	const int cell = GetEmptyInventory(item->GetSize());
	if (cell == -1)
		return false; // full bag: the drop stays on the ground for the owner
	item->AddToCharacter(this, TItemPos(INVENTORY, cell));
	ItemGetPacket(item->GetVnum(), item->GetCount());
	LogManager::instance().ItemLog(this, item, "BASE_LOOT", item->GetName());
#ifdef ENABLE_CONTRACTS
	ContractProgress(Contract::PickMaterials, 1);
#endif
	return true;
}
#endif
