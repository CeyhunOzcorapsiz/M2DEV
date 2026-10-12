"""Build the real application's resize/rollback functions against fake Win32/D3D."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[3]
out = Path(sys.argv[1])
source = (root / 'm2dev-client-src/src/UserInterface/PythonApplicationEvent.cpp').read_text(encoding='utf-8')

def function(signature):
    start = source.index(signature)
    brace = source.index('{', start)
    masked = re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"', lambda m: ' '*len(m[0]), source)
    depth = 0
    for end in range(brace, len(source)):
        if masked[end] == '{': depth += 1
        if masked[end] == '}':
            depth -= 1
            if not depth: return source[start:end+1]
    raise RuntimeError('unclosed resize function')

test = r'''
#include "EterLib/WindowResize.h"
#include <cstdint>
#include <cstdlib>
#define CHECK(v) do { if (!(v)) std::abort(); } while(false)
using LONG=long;
struct RECT { LONG left,top,right,bottom; };
constexpr int SW_RESTORE=9, GWL_STYLE=1, GWL_EXSTYLE=2;
constexpr int SWP_NOMOVE=1, SWP_NOZORDER=2, SWP_NOACTIVATE=4;
RECT rect{100,200,1100,900};
int adjusted=0, positioned=0, shown=0, resets=0;
bool zoomed=false, adjustOK=true, positionOK=true;
bool GetClientRect(void*,RECT* out) { *out=rect; return true; }
bool IsZoomed(void*) { return zoomed; }
void ShowWindow(void*,int) { ++shown; }
long GetWindowLongW(void*,int) { return 0; }
void* GetMenu(void*) { return nullptr; }
bool AdjustWindowRectEx(RECT* r,long,bool,long) { ++adjusted; r->right+=16; r->bottom+=39; return adjustOK; }
bool SetWindowPos(void*,void*,int,int,int width,int height,int) {
    ++positioned; CHECK(width==816 && height==639); return positionOK;
}
template<class... T> void TraceError(T...) {}
namespace UI {
struct CWindowManager {
    int width=800,height=600,resWidth=800,resHeight=600;
    static CWindowManager& Instance() { static CWindowManager instance; return instance; }
    void SetResolution(int w,int h) { resWidth=w; resHeight=h; }
    void SetScreenSize(int w,int h) { width=w; height=h; }
};
}
struct Device {
    window_resize::Result result=window_resize::Result::Applied;
    window_resize::Size seen;
    window_resize::Result ResizeWindowBackBuffer(window_resize::Size size) { ++resets; seen=size; return result; }
};
struct CPythonApplication {
    bool m_isWindowed=true,m_isMinimizedWnd=false,m_applyingClientResize=false,m_inSizeMove=false;
    uint32_t m_dwWidth=800,m_dwHeight=600;
    void* m_hWnd=nullptr;
    window_resize::Pending m_pendingClientResize;
    Device m_grpDevice;
    void OnSizeChange(int,int);
    void QueueClientResize();
    bool ApplyPendingClientResize();
};
FUNCTIONS
int main() {
    CPythonApplication app;
    app.QueueClientResize();
    app.m_inSizeMove=true;
    CHECK(app.ApplyPendingClientResize() && resets==0);
    app.m_inSizeMove=false; app.m_isMinimizedWnd=true;
    CHECK(app.ApplyPendingClientResize() && resets==0);
    app.m_isMinimizedWnd=false;
    CHECK(app.ApplyPendingClientResize() && resets==1);
    CHECK(app.m_grpDevice.seen.width==1000 && app.m_grpDevice.seen.height==700);
    CHECK(app.m_dwWidth==1000 && app.m_dwHeight==700);
    auto& ui=UI::CWindowManager::Instance();
    CHECK(ui.width==1000 && ui.height==700 && ui.resWidth==1000 && ui.resHeight==700);
    CHECK(app.ApplyPendingClientResize() && resets==1);
    app.m_applyingClientResize=true; app.QueueClientResize(); app.m_applyingClientResize=false;
    CHECK(app.ApplyPendingClientResize() && resets==1);
    app.OnSizeChange(800,600);
    app.m_grpDevice.result=window_resize::Result::RolledBack;
    zoomed=true; app.QueueClientResize();
    CHECK(app.ApplyPendingClientResize() && positioned==1 && shown==1 && !app.m_applyingClientResize);
    CHECK(app.m_dwWidth==800 && app.m_dwHeight==600 && ui.width==800 && ui.height==600);
    adjustOK=false; app.QueueClientResize(); CHECK(!app.ApplyPendingClientResize());
    CHECK(!app.m_applyingClientResize);
    adjustOK=true; positionOK=false; app.QueueClientResize(); CHECK(!app.ApplyPendingClientResize());
    CHECK(!app.m_applyingClientResize);
    app.m_grpDevice.result=window_resize::Result::Fatal; app.QueueClientResize();
    CHECK(!app.ApplyPendingClientResize() && !app.m_applyingClientResize);
    app.m_isWindowed=false; app.QueueClientResize();
    int previous=resets; CHECK(app.ApplyPendingClientResize() && resets==previous);
}
'''
test = test.replace('FUNCTIONS', '\n'.join(function(s) for s in (
    'void CPythonApplication::OnSizeChange(', 'void CPythonApplication::QueueClientResize(',
    'bool CPythonApplication::ApplyPendingClientResize(')))
(out / 'application_tests.cpp').write_text(test, encoding='utf-8')
