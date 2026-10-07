#pragma once

#include <cstdint>
#include <limits>

namespace arts_rules
{
constexpr uint32_t MomentumDuration = 7000;
constexpr uint8_t MomentumCap = 5;

inline uint32_t MomentumRemaining(uint32_t now, uint32_t deadline)
{
    const uint32_t remaining = deadline - now;
    return remaining <= MomentumDuration ? remaining : 0;
}

inline int ScaleDamage(int value, uint32_t numerator, uint32_t denominator = 100)
{
    if (value <= 0 || denominator == 0)
        return 0;
    const int64_t scaled = static_cast<int64_t>(value) * numerator / denominator;
    return scaled > (std::numeric_limits<int>::max)() ?
        (std::numeric_limits<int>::max)() : static_cast<int>(scaled);
}
}
