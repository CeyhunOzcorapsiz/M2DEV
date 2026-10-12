#pragma once

// Deliberately opt-in until Paragon/item persistence and the authoritative
// equip transaction exist. This is a build rule core, not a combat hook.
#ifdef ENABLE_EMBLEM_V2
#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace emblem
{
enum class Role : uint8_t { Core = 1, Support = 2 };
struct Definition
{
    uint32_t id;
    uint8_t job;
    uint8_t skillGroup;
    uint8_t school;
    Role role;
};
enum class Error : uint8_t
{
    None, InvalidCatalog, UnknownSeal, WrongClass, DuplicateSeal, MultipleCores
};
struct BuildResult
{
    Error error = Error::None;
    uint8_t offendingSlot = 0;
    uint32_t coreId = 0;
    std::array<uint8_t, 16> schoolCounts{};
    uint16_t resonance3 = 0;
    uint16_t resonance6 = 0;
};

class BuildRules
{
public:
    // Catalogue replacement is all-or-nothing; a broken reload preserves the
    // previous valid definitions. Item ownership/cost checks belong to callers.
    bool ReplaceCatalog(const std::vector<Definition>& definitions)
    {
        if (definitions.empty() || definitions.size() > 96)
            return false;
        std::array<uint8_t, 16> schools{};
        std::array<uint8_t, 16> cores{};
        std::array<int, 16> owners{};
        owners.fill(-1);
        for (std::size_t i = 0; i < definitions.size(); ++i)
        {
            const auto& def = definitions[i];
            if (!def.id || def.job > 3 || def.skillGroup < 1 || def.skillGroup > 2 ||
                def.school >= 16 || (def.role != Role::Core && def.role != Role::Support))
                return false;
            for (std::size_t j = 0; j < i; ++j)
                if (definitions[j].id == def.id)
                    return false;
            const int owner = def.job * 2 + def.skillGroup - 1;
            if (owners[def.school] != -1 && owners[def.school] != owner)
                return false;
            owners[def.school] = owner;
            ++schools[def.school];
            if (def.role == Role::Core)
                ++cores[def.school];
        }
        std::array<uint8_t, 8> ownerSchools{};
        for (std::size_t school = 0; school < schools.size(); ++school)
        {
            if (!schools[school])
                continue;
            if (schools[school] != 6 || cores[school] != 1)
                return false;
            if (++ownerSchools[owners[school]] > 2)
                return false;
        }
        for (const auto count : ownerSchools)
            if (count != 0 && count != 2)
                return false;
        m_definitions = definitions;
        return true;
    }

    BuildResult Validate(uint8_t job, uint8_t skillGroup,
                         const std::array<uint32_t, 6>& slots) const
    {
        BuildResult result;
        if (m_definitions.empty())
        {
            result.error = Error::InvalidCatalog;
            return result;
        }
        if (job > 3 || skillGroup < 1 || skillGroup > 2)
        {
            result.error = Error::WrongClass;
            return result;
        }
        for (uint8_t slot = 0; slot < slots.size(); ++slot)
        {
            const uint32_t id = slots[slot];
            if (!id)
                continue;
            auto fail = [slot](Error error) {
                BuildResult rejected;
                rejected.error = error;
                rejected.offendingSlot = slot;
                return rejected; // No partial core/resonance result on failure.
            };
            const Definition* definition = nullptr;
            for (const auto& def : m_definitions)
                if (def.id == id)
                {
                    definition = &def;
                    break;
                }
            if (!definition)
                return fail(Error::UnknownSeal);
            if (definition->job != job || definition->skillGroup != skillGroup)
                return fail(Error::WrongClass);
            for (uint8_t previous = 0; previous < slot; ++previous)
                if (slots[previous] == id)
                    return fail(Error::DuplicateSeal);
            if (definition->role == Role::Core)
            {
                if (result.coreId)
                    return fail(Error::MultipleCores);
                result.coreId = id;
            }
            ++result.schoolCounts[definition->school];
        }
        for (uint8_t school = 0; school < 16; ++school)
        {
            if (result.schoolCounts[school] >= 3)
                result.resonance3 |= static_cast<uint16_t>(1u << school);
            if (result.schoolCounts[school] == 6)
                result.resonance6 |= static_cast<uint16_t>(1u << school);
        }
        return result;
    }

private:
    std::vector<Definition> m_definitions;
};
}
#endif
