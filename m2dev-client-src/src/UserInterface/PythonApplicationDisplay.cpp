#include "StdAfx.h"
#include "PythonApplication.h"
#ifdef ENABLE_WINDOW_RESIZE
#include "WindowDisplay.h"

bool CPythonApplication::RestoreDisplay()
{
    m_displayDeadline = 0;
    if (!m_displayLiveChanged) return true;
    m_displayLiveChanged = false;
    m_applyingClientResize = true;
    const auto reset = m_grpDevice.ResizeWindowBackBuffer(m_displaySize);
    // Any failed restoration stops before another D3D call.
    bool ok = reset == window_resize::Result::Applied;
    if (ok) {
        ok = window_display::Style(m_hWnd, m_displayStyle) &&
            SetWindowPlacement(m_hWnd, &m_displayPlacement) &&
            SetWindowPos(m_hWnd, nullptr, 0,0,0,0,
                SWP_FRAMECHANGED|SWP_NOMOVE|SWP_NOSIZE|SWP_NOZORDER|SWP_NOACTIVATE);
        if (ok) OnSizeChange(m_displaySize.width, m_displaySize.height);
        RECT rect{};
        if (ok && ::GetWindowRect(m_hWnd,&rect) && !MonitorFromRect(&rect,MONITOR_DEFAULTTONULL)) {
            MONITORINFO info{}; info.cbSize=sizeof(info);
            ok=GetMonitorInfoW(MonitorFromRect(&rect,MONITOR_DEFAULTTONEAREST),&info)!=0;
            if (ok) {
                rect=window_display::Fit(rect,info.rcWork,false);
                ok=SetWindowPos(m_hWnd,nullptr,rect.left,rect.top,rect.right-rect.left,rect.bottom-rect.top,
                    SWP_NOZORDER|SWP_NOACTIVATE)!=0;
                RECT client{};
                ok=ok && ::GetClientRect(m_hWnd,&client);
                if (ok) {
                    const window_resize::Size size{uint32_t(client.right),uint32_t(client.bottom)};
                    ok=m_grpDevice.ResizeWindowBackBuffer(size)==window_resize::Result::Applied;
                    if (ok) OnSizeChange(size.width,size.height);
                }
            }
        }
    }
    m_applyingClientResize = false;
    window_resize::Size discarded;
    m_pendingClientResize.Take(discarded);
    if (!ok) {
        TraceError("Display restoration failed; stopping before further rendering");
        m_displayFatal = true;
    }
    return ok;
}

bool CPythonApplication::CancelDisplay()
{
    return !m_displayFatal && (!m_displayDeadline || RestoreDisplay());
}

bool CPythonApplication::CheckDisplayTimeout()
{
    if (m_displayFatal) return false;
    if (m_displayTopologyChanged) {
        m_displayTopologyChanged=false;
        if (!CancelDisplay()) return false;
        if (m_isWindowed) {
            auto saved=*m_pySystem.GetConfig();
            auto temporary=saved;
            temporary.displayMode=(GetWindowLongW(m_hWnd,GWL_STYLE)&WS_CAPTION) ? 0 : 1;
            if (temporary.displayMode==0) { temporary.width=m_dwWidth; temporary.height=m_dwHeight; }
            m_pySystem.SetConfig(&temporary);
            const bool ok=InitializeDisplay();
            m_pySystem.SetConfig(&saved);
            if (!ok) { m_displayFatal=true; return false; }
        }
    }
    if (m_displayDeadline && GetTickCount64() >= m_displayDeadline)
        return RestoreDisplay();
    return true;
}

int CPythonApplication::PreviewDisplay(int mode, int monitor, bool centered, int width, int height)
{
    if (!CancelDisplay() || m_inSizeMove || m_isMinimizedWnd || mode<0 || mode>2)
        return 0;
    if (!ApplyPendingClientResize()) { m_displayFatal=true; return 0; }
    const auto monitors = window_display::Monitors();
    if (monitor<0 || size_t(monitor)>=monitors.size()) return 0;
    // Legacy fullscreen changes the primary desktop and cannot move adapters live.
    if (mode==2 && !(monitors[monitor].dwFlags & MONITORINFOF_PRIMARY)) return 0;
    window_display::Resolution selected{};
    if (width || height) {
        const auto sizes=window_display::Resolutions(monitors[monitor],mode);
        const auto it=std::find_if(sizes.begin(),sizes.end(),[&](const auto& size) {
            return size.width==width && size.height==height;
        });
        if (it==sizes.end()) return 0;
        selected=*it;
    }
    m_displayPlacement = {};
    m_displayPlacement.length = sizeof(m_displayPlacement);
    if (!GetWindowPlacement(m_hWnd, &m_displayPlacement)) return 0;
    m_displayStyle = GetWindowLongW(m_hWnd, GWL_STYLE);
    m_displaySize = {uint32_t(m_dwWidth),uint32_t(m_dwHeight)};
    m_displayConfig = *m_pySystem.GetConfig();
    m_displayConfig.displayMode = mode;
    m_displayConfig.bWindowed = mode!=2;
    strcpy_s(m_displayConfig.displayMonitor, monitors[monitor].szDevice);
    m_displayConfig.displayCentered = centered;
    RECT savedRect{};
    if (!::GetWindowRect(m_hWnd,&savedRect)) return 0;
    m_displayConfig.displayX = savedRect.left-monitors[monitor].rcWork.left;
    m_displayConfig.displayY = savedRect.top-monitors[monitor].rcWork.top;
    if (m_isWindowed && mode!=2 && (m_displayStyle & WS_CAPTION)) {
        m_displayConfig.width = m_dwWidth;
        m_displayConfig.height = m_dwHeight;
    }
    if (selected.width && mode!=1) {
        m_displayConfig.width=selected.width;
        m_displayConfig.height=selected.height;
        if (mode==2) m_displayConfig.frequency=selected.frequency;
    }
    m_displayLiveChanged=false;
    m_displayDeadline = GetTickCount64()+15000;
    if (!m_isWindowed || mode==2) return 2; // explicit restart, no desktop switch in preview

    m_displayLiveChanged=true;
    m_applyingClientResize = true;
    const LONG style = window_display::ModeStyle(mode,m_displayStyle);
    RECT target = monitors[monitor].rcMonitor;
    if (mode==0) {
        target = {0,0,LONG(m_displayConfig.width),LONG(m_displayConfig.height)};
        if (!AdjustWindowRectEx(&target, style, FALSE, GetWindowLongW(m_hWnd,GWL_EXSTYLE))) {
            m_applyingClientResize=false; RestoreDisplay(); return 0;
        }
        const LONG width = target.right-target.left, height=target.bottom-target.top;
        RECT current{};
        if (!::GetWindowRect(m_hWnd,&current)) { m_applyingClientResize=false; RestoreDisplay(); return 0; }
        target = {current.left,current.top,current.left+width,current.top+height};
        target = window_display::Fit(target,monitors[monitor].rcWork,centered);
    }
    ShowWindow(m_hWnd,SW_RESTORE);
    bool ok = window_display::Style(m_hWnd,style) &&
        SetWindowPos(m_hWnd,nullptr,target.left,target.top,target.right-target.left,target.bottom-target.top,
            SWP_FRAMECHANGED|SWP_NOZORDER|SWP_NOACTIVATE);
    RECT client{};
    ok = ok && ::GetClientRect(m_hWnd,&client);
    if (ok) {
        const window_resize::Size size{uint32_t(client.right),uint32_t(client.bottom)};
        const auto reset = m_grpDevice.ResizeWindowBackBuffer(size);
        if (reset==window_resize::Result::Fatal) {
            m_displayFatal=true;
            m_displayDeadline=0;
        }
        ok = reset==window_resize::Result::Applied;
        if (ok) OnSizeChange(size.width,size.height);
    }
    m_applyingClientResize = false;
    if (!ok) { if (!m_displayFatal) RestoreDisplay(); return 0; }
    window_resize::Size discarded;
    m_pendingClientResize.Take(discarded);
    return 1;
}

bool CPythonApplication::ConfirmDisplay()
{
    // Timer lives in native code: hidden UI and late input cannot bypass expiry.
    if (!CheckDisplayTimeout() || !m_displayDeadline) return false;
    const auto monitors=window_display::Monitors();
    const int monitor=window_display::Find(monitors,m_displayConfig.displayMonitor);
    if (monitors.empty() || _stricmp(monitors[monitor].szDevice,m_displayConfig.displayMonitor)) {
        RestoreDisplay(); return false;
    }
    auto previous=*m_pySystem.GetConfig();
    auto next=previous; // retain scene/audio changes staged by the same Apply operation
    next.displayMode=m_displayConfig.displayMode;
    next.bWindowed=m_displayConfig.bWindowed;
    strcpy_s(next.displayMonitor,m_displayConfig.displayMonitor);
    next.displayCentered=m_displayConfig.displayCentered;
    next.displayX=m_displayConfig.displayX;
    next.displayY=m_displayConfig.displayY;
    next.width=m_displayConfig.width;
    next.height=m_displayConfig.height;
    next.frequency=m_displayConfig.frequency;
    if (m_isWindowed && next.displayMode!=2) {
        RECT rect{};
        if (!::GetWindowRect(m_hWnd,&rect)) { RestoreDisplay(); return false; }
        next.displayX=rect.left-monitors[monitor].rcWork.left;
        next.displayY=rect.top-monitors[monitor].rcWork.top;
        if (next.displayMode==0) { next.width=m_dwWidth; next.height=m_dwHeight; }
    }
    m_pySystem.SetConfig(&next);
    if (!m_pySystem.SaveConfig()) {
        m_pySystem.SetConfig(&previous);
        RestoreDisplay();
        return false;
    }
    m_displayDeadline=0;
    return true;
}

bool CPythonApplication::InitializeDisplay()
{
    if (!m_isWindowed) return true; // retain existing fullscreen compatibility path
    auto config=*m_pySystem.GetConfig();
    auto monitors=window_display::Monitors();
    if (monitors.empty()) return false;
    const int monitor=window_display::Find(monitors,config.displayMonitor);
    m_applyingClientResize=true;
    RECT target{0,0,LONG(config.width),LONG(config.height)};
    const LONG style=window_display::ModeStyle(config.displayMode,GetWindowLongW(m_hWnd,GWL_STYLE));
    bool ok=window_display::Style(m_hWnd,style);
    if (config.displayMode==1) target=monitors[monitor].rcMonitor;
    else {
        ok=ok && AdjustWindowRectEx(&target,style,FALSE,GetWindowLongW(m_hWnd,GWL_EXSTYLE));
        const LONG width=target.right-target.left,height=target.bottom-target.top;
        target={monitors[monitor].rcWork.left+std::clamp(config.displayX,-16384,16384),
            monitors[monitor].rcWork.top+std::clamp(config.displayY,-16384,16384),0,0};
        target.right=target.left+width; target.bottom=target.top+height;
        target=window_display::Fit(target,monitors[monitor].rcWork,config.displayCentered);
    }
    ok=ok && SetWindowPos(m_hWnd,nullptr,target.left,target.top,target.right-target.left,target.bottom-target.top,
        SWP_FRAMECHANGED|SWP_NOZORDER|SWP_NOACTIVATE);
    RECT client{};
    ok=ok && ::GetClientRect(m_hWnd,&client);
    if (ok) {
        const window_resize::Size size{uint32_t(client.right),uint32_t(client.bottom)};
        ok=m_grpDevice.ResizeWindowBackBuffer(size)==window_resize::Result::Applied;
        if (ok) OnSizeChange(size.width,size.height);
    }
    m_applyingClientResize=false;
    window_resize::Size discarded;
    m_pendingClientResize.Take(discarded); // discard pre-device/startup WM_SIZE dimensions
    return ok;
}
#endif
