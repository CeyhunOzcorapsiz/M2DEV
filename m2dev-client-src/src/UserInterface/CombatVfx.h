#pragma once
#ifdef ENABLE_COMBAT_VFX
#include <cstdint>
class CInstanceBase;
// K19 "çatapat": every own hit draws up to four layers picked from locale/common/vfx_profile.txt
// (no effect path is hard-coded): base (subclass), signature (worn core school), mark modifier
// (family of the marks on the last used skill) and a critical accent. A budget keeps every hit
// readable: at most one layered burst per target every 150 ms and 12 bursts per second in total.
namespace CombatVfx {
void OnOwnHit(CInstanceBase* victim, uint8_t damageFlags);
void SetCoreSchool(int resourceType);            // GC::EMBLEM_STATE resourceType (school + 1, 0 = none)
void SetSkillMarks(uint8_t skill, uint8_t choices);
void NoteSkillUse(uint32_t skill);
}
#endif
