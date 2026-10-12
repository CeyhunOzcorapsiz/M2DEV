#pragma once
#include <algorithm>
#include <cstdint>

// Logical UI coordinates are independent of the world/device viewport.
namespace ui_scale {
inline bool Valid(int percent) { return percent == 100 || percent == 125 || percent == 150; }
inline int Effective(int requested, int width, int height) {
    return Valid(requested) && int64_t(width)*100/requested >= 800 &&
        int64_t(height)*100/requested >= 600 ? requested : 100;
}
inline long Logical(long physical, int percent) { return long(int64_t(physical)*100/percent); }
inline long Map(long value, long from, long to) {
    return from > 0 ? long(int64_t(value)*to/from) : 0;
}
inline long Edge(long value, long from, long to, bool upper) {
    if (from <= 0 || to <= 0) return 0;
    const int64_t bounded = std::clamp<int64_t>(value, 0, from);
    return long((bounded*to + (upper ? from-1 : 0))/from);
}
}
