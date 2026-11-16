#include "stdafx.h"
#include "char.h"
#include "sectree_manager.h"
#include "common/world_gates.h"

// K30: a player who walks into a gate rectangle is warped to the other side. Same guards as
// the classic warp NPC (no hack flag, no open trade/shop/storage), a short cooldown so one
// step cannot queue several warps, and the zone's level gate.
void CHARACTER::CheckWorldGate()
{
	if (!GetDesc() || IsDead() || IsStun())
		return;

	LPSECTREE_MAP map = SECTREE_MANAGER::instance().GetMap(GetMapIndex());
	if (!map)
		return;

	const WorldGates::Gate* gate = WorldGates::Find(GetMapIndex(), int32_t(GetX() - map->m_setting.iBaseX), int32_t(GetY() - map->m_setting.iBaseY));
	if (!gate)
		return;

	const DWORD now = get_dword_time();
	if (now < m_dwNextWorldGate)
		return;
	m_dwNextWorldGate = now + WorldGates::CooldownMs;

	if (IsHack() || !CanHandleItem(false, true))
		return;

	if (GetLevel() < gate->minLevel)
	{
		ChatPacket(CHAT_TYPE_COMMAND, "WorldGateLevel %u", unsigned(gate->minLevel));   // the client words it
		return;
	}

	sys_log(0, "WORLD_GATE %s map %ld -> %ld (%u, %u)", GetName(), GetMapIndex(), gate->destMap, gate->destX, gate->destY);
	WarpSet(long(gate->destX), long(gate->destY));
}
