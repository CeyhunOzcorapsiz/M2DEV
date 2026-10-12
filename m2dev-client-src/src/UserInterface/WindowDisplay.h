#pragma once
#include <windows.h>
#include <algorithm>
#include <vector>
#include <cstring>

namespace window_display {
inline BOOL CALLBACK Enumerate(HMONITOR monitor, HDC, LPRECT, LPARAM data) {
    MONITORINFOEXA info{};
    info.cbSize = sizeof(info);
    if (GetMonitorInfoA(monitor, &info))
        reinterpret_cast<std::vector<MONITORINFOEXA>*>(data)->push_back(info);
    return TRUE;
}
inline std::vector<MONITORINFOEXA> Monitors() {
    std::vector<MONITORINFOEXA> result;
    EnumDisplayMonitors(nullptr, nullptr, Enumerate, reinterpret_cast<LPARAM>(&result));
    std::stable_sort(result.begin(), result.end(), [](const auto& a, const auto& b) {
        return (a.dwFlags & MONITORINFOF_PRIMARY) && !(b.dwFlags & MONITORINFOF_PRIMARY);
    });
    return result;
}
inline int Find(const std::vector<MONITORINFOEXA>& monitors, const char* name) {
    for (size_t i=0; i<monitors.size(); ++i)
        if (_stricmp(monitors[i].szDevice, name) == 0) return int(i);
    return 0; // unplugged monitor or legacy config
}
// Place the entire outer frame in a work area, including negative desktop origins.
inline RECT Fit(RECT rect, const RECT& work, bool centered) {
    const LONG width = std::min(rect.right-rect.left, work.right-work.left);
    const LONG height = std::min(rect.bottom-rect.top, work.bottom-work.top);
    rect.left = centered ? work.left + (work.right-work.left-width)/2 :
        std::clamp(rect.left, work.left, work.right-width);
    rect.top = centered ? work.top + (work.bottom-work.top-height)/2 :
        std::clamp(rect.top, work.top, work.bottom-height);
    rect.right = rect.left+width;
    rect.bottom = rect.top+height;
    return rect;
}
inline LONG ModeStyle(int mode, LONG previous) {
    // Keep visibility/input/clipping bits; replace only the window's frame mode.
    return (mode==1 ? WS_POPUP : WS_OVERLAPPEDWINDOW) |
        (previous & (WS_VISIBLE|WS_DISABLED|WS_CLIPCHILDREN|WS_CLIPSIBLINGS));
}
inline bool Style(HWND window, LONG style) {
    SetLastError(0);
    return SetWindowLongW(window, GWL_STYLE, style) != 0 || GetLastError() == 0;
}
} // namespace window_display
