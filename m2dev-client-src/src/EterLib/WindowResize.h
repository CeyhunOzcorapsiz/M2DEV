#pragma once

#include <cstdint>

namespace window_resize
{
struct Size
{
    uint32_t width = 0;
    uint32_t height = 0;
    bool Valid() const { return width > 0 && height > 0 && width <= 16384 && height <= 16384; }
};

enum class Result { Rejected, Applied, RolledBack, Fatal };

// ResetEx mutates its input, even on success. Never pass the committed config.
template<class Parameters, class Reset>
Result Apply(Parameters& committed, Size size, Reset reset)
{
    if (!size.Valid() || !committed.Windowed)
        return Result::Rejected;
    if (committed.BackBufferWidth == size.width && committed.BackBufferHeight == size.height)
        return Result::Applied;
    auto requested = committed;
    requested.BackBufferWidth = size.width;
    requested.BackBufferHeight = size.height;
    auto input = requested;
    if (reset(input))
    {
        committed = requested;
        return Result::Applied;
    }
    input = committed;
    return reset(input) ? Result::RolledBack : Result::Fatal;
}

class Pending
{
public:
    void Queue(Size size) { if (size.Valid()) { m_size = size; m_pending = true; } }
    bool Take(Size& size)
    {
        if (!m_pending) return false;
        size = m_size;
        m_pending = false;
        return true;
    }
private:
    Size m_size;
    bool m_pending = false;
};
}
