#pragma once

#include <cstdint>
#include <limits>

namespace level_rules
{
constexpr int StatLevelCap = 125;
constexpr int DeltaCount = 31;

inline int DeltaIndex(std::int64_t playerLevel, std::int64_t mobLevel)
{
    // Public callers use 16-bit levels; signed subtraction avoids unsigned wrap.
    const auto delta = mobLevel + 15 - playerLevel;
    return delta < 0 ? 0 : delta >= DeltaCount ? DeltaCount - 1 : static_cast<int>(delta);
}

inline int StatPoints(int level, int step)
{
    const int cappedLevel = level < 1 ? 1 : level > StatLevelCap ? StatLevelCap : level;
    const int cappedStep = level >= 1 && level < StatLevelCap ? (step < 0 ? 0 : step > 3 ? 3 : step) : 0;
    return (cappedLevel - 1) * 3 + cappedStep;
}

inline int ClampExp(std::int64_t value)
{
    return value < 0 ? 0 : value > (std::numeric_limits<int>::max)() ?
        (std::numeric_limits<int>::max)() : static_cast<int>(value);
}

inline int ScaleExp(int value, std::int64_t percent)
{
    return ClampExp(static_cast<std::int64_t>(value) * percent / 100);
}

inline int AddExpBonus(int value, int percent)
{
    return ClampExp(static_cast<std::int64_t>(value) + static_cast<std::int64_t>(value) * percent / 100);
}
}
