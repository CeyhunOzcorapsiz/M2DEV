#pragma once
#include <windows.h>
#include <algorithm>
#include <vector>
#include <cstring>
#include <cstdint>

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
struct Resolution { uint32_t width, height, frequency; };
inline std::vector<Resolution> Resolutions(const MONITORINFOEXA& monitor, int mode) {
    std::vector<Resolution> result;
    if (mode<0 || mode>2) return result;
    if (mode==1) return {{uint32_t(monitor.rcMonitor.right-monitor.rcMonitor.left),
                         uint32_t(monitor.rcMonitor.bottom-monitor.rcMonitor.top),0}};
    const LONG style=WS_OVERLAPPEDWINDOW;
    if (mode==0) {
        for (const auto size : {Resolution{800,600,0},Resolution{1024,768,0},Resolution{1280,720,0},
                               Resolution{1280,800,0},Resolution{1366,768,0},Resolution{1600,900,0},
                               Resolution{1920,1080,0},Resolution{2560,1440,0}}) {
            RECT frame{0,0,LONG(size.width),LONG(size.height)};
            if (AdjustWindowRectEx(&frame,style,FALSE,0) &&
                frame.right-frame.left<=monitor.rcWork.right-monitor.rcWork.left &&
                frame.bottom-frame.top<=monitor.rcWork.bottom-monitor.rcWork.top) result.push_back(size);
        }
    }
    for (DWORD index=0; index<16384; ++index) {
        DEVMODEA dm{}; dm.dmSize=sizeof(dm);
        if (!EnumDisplaySettingsA(monitor.szDevice,index,&dm)) break;
        if (dm.dmBitsPerPel!=32 || dm.dmPelsWidth<800 || dm.dmPelsHeight<600 ||
            dm.dmPelsWidth>8192 || dm.dmPelsHeight>8192) continue;
        RECT frame{0,0,LONG(dm.dmPelsWidth),LONG(dm.dmPelsHeight)};
        if (mode==0 && (!AdjustWindowRectEx(&frame,style,FALSE,0) ||
            frame.right-frame.left>monitor.rcWork.right-monitor.rcWork.left ||
            frame.bottom-frame.top>monitor.rcWork.bottom-monitor.rcWork.top)) continue;
        result.push_back({dm.dmPelsWidth,dm.dmPelsHeight,dm.dmDisplayFrequency});
    }
    std::sort(result.begin(),result.end(),[](const auto& a,const auto& b) {
        if (a.width!=b.width) return a.width<b.width;
        if (a.height!=b.height) return a.height<b.height;
        // Prefer 60Hz when available; otherwise choose the lowest supported refresh.
        if ((a.frequency==60)!=(b.frequency==60)) return a.frequency==60;
        return a.frequency<b.frequency;
    });
    result.erase(std::unique(result.begin(),result.end(),[](const auto& a,const auto& b) {
        return a.width==b.width && a.height==b.height;
    }),result.end());
    return result;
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
