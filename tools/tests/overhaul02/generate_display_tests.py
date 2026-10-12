from pathlib import Path
import sys
root=Path(__file__).resolve().parents[3]
source=(root/'m2dev-client-src/src/UserInterface/PythonApplicationDisplay.cpp').read_text(encoding='utf-8')
source=source[source.index('bool CPythonApplication::RestoreDisplay()'):].rsplit('#endif',1)[0]
prefix=r"""
#include <windows.h>
#include <cstdlib>
#include <cstdio>
#include "UserInterface/WindowDisplay.h"
#include "EterLib/WindowResize.h"
#define CHECK(v) do { if (!(v)) { fprintf(stderr,"CHECK failed at %d: %s\n",__LINE__,#v); std::abort(); } } while(false)
ULONGLONG now=100;
ULONGLONG TestTime() { return now; }
#define GetTickCount64 TestTime
// Never show the isolated regression window on the user's desktop.
BOOL HiddenShow(HWND,int) { return TRUE; }
#define ShowWindow HiddenShow
template<class... T> void TraceError(T...) {}
struct CPythonSystem {
 struct TConfig {
  int displayMode=0; bool bWindowed=true;
  char displayMonitor[32]{}; bool displayCentered=true;
  int displayX=0,displayY=0; DWORD width=1024,height=768,frequency=60;
  int scene=0;
 } config;
 bool saveOK=true; int saves=0;
 TConfig* GetConfig() { return &config; }
 void SetConfig(TConfig* c) { config=*c; }
 bool SaveConfig() { ++saves; return saveOK; }
};
struct Device {
 window_resize::Result next=window_resize::Result::Applied;
 int calls=0;
 window_resize::Result ResizeWindowBackBuffer(window_resize::Size) {
  ++calls; auto result=next; next=window_resize::Result::Applied; return result;
 }
};
struct CPythonApplication {
 HWND m_hWnd{}; CPythonSystem m_pySystem; Device m_grpDevice;
 bool m_inSizeMove=false,m_isMinimizedWnd=false,m_isWindowed=true,m_applyingClientResize=false;
 DWORD m_dwWidth=1024,m_dwHeight=768;
 WINDOWPLACEMENT m_displayPlacement{}; LONG m_displayStyle=0;
 window_resize::Size m_displaySize; CPythonSystem::TConfig m_displayConfig{};
 ULONGLONG m_displayDeadline=0; bool m_displayFatal=false,m_displayLiveChanged=false,m_displayTopologyChanged=false;
 window_resize::Pending m_pendingClientResize;
 void OnSizeChange(int w,int h) { m_dwWidth=w; m_dwHeight=h; }
 bool ApplyPendingClientResize() { return true; }
 bool RestoreDisplay(); bool CancelDisplay(); bool CheckDisplayTimeout();
 int PreviewDisplay(int,int,bool,int=0,int=0); bool ConfirmDisplay(); bool InitializeDisplay();
};
"""
tests=r"""
int main() {
 CHECK(window_display::ModeStyle(1,WS_VISIBLE|WS_DISABLED|WS_CAPTION)&WS_VISIBLE);
 CHECK(window_display::ModeStyle(0,WS_VISIBLE|WS_CLIPCHILDREN)&WS_CLIPCHILDREN);
 CHECK(!(window_display::ModeStyle(1,WS_VISIBLE|WS_CAPTION)&WS_CAPTION));
 // Desktop origins may be negative; stale offsets and oversized frames stay visible.
 const RECT work{-1920,-100,-100,980};
 auto rect=window_display::Fit({99999,99999,100999,100799},work,false);
 CHECK(rect.right==work.right && rect.bottom==work.bottom);
 rect=window_display::Fit({-50000,-50000,-49000,-49200},work,true);
 CHECK(rect.left==-1510 && rect.top==40);
 auto monitors=window_display::Monitors(); CHECK(!monitors.empty());
 CHECK(monitors[0].dwFlags & MONITORINFOF_PRIMARY);
 CHECK(window_display::Find(monitors,"unplugged-display")==0);
 WNDCLASSW wc{}; wc.lpfnWndProc=DefWindowProcW; wc.hInstance=GetModuleHandleW(nullptr); wc.lpszClassName=L"M2DEVDisplayRegression";
 CHECK(RegisterClassW(&wc));
 CPythonApplication app;
 app.m_hWnd=CreateWindowW(wc.lpszClassName,L"isolated hidden test",WS_OVERLAPPEDWINDOW,40,50,1040,807,nullptr,nullptr,wc.hInstance,nullptr);
 CHECK(app.m_hWnd);
 RECT before{},after{}; GetWindowRect(app.m_hWnd,&before);
 strcpy_s(app.m_pySystem.config.displayMonitor,"unplugged-display");
 app.m_pySystem.config.displayCentered=false;
 app.m_pySystem.config.displayX=50000;
 app.m_pySystem.config.displayY=-50000;
 app.m_pendingClientResize.Queue({800,600});
 CHECK(app.InitializeDisplay());
 window_resize::Size queued; CHECK(!app.m_pendingClientResize.Take(queued));
 GetWindowRect(app.m_hWnd,&before);
 CHECK(before.left>=monitors[0].rcWork.left && before.right<=monitors[0].rcWork.right);
 CHECK(before.top>=monitors[0].rcWork.top && before.bottom<=monitors[0].rcWork.bottom);
 CHECK(app.PreviewDisplay(0,0,true,-1,600)==0);
 CHECK(app.PreviewDisplay(0,0,true,800,0)==0);
 CHECK(app.PreviewDisplay(0,0,true,99999,99999)==0);
 const auto sizes=window_display::Resolutions(monitors[0],0);
 if (!sizes.empty()) {
  const auto size=sizes.front();
  CHECK(app.PreviewDisplay(0,0,true,size.width,size.height)==1);
  CHECK(app.m_dwWidth==size.width && app.m_dwHeight==size.height);
  CHECK(app.CancelDisplay() && app.m_dwWidth==1024 && app.m_dwHeight==768);
 }
 CHECK(window_display::Resolutions(monitors[0],1).size()==1);
 CHECK(window_display::Resolutions(monitors[0],-1).empty());
 CHECK(app.PreviewDisplay(-1,0,true)==0);
 CHECK(app.PreviewDisplay(1,9999,true)==0);
 app.m_isMinimizedWnd=true; CHECK(app.PreviewDisplay(1,0,true)==0); app.m_isMinimizedWnd=false;
 app.m_inSizeMove=true; CHECK(app.PreviewDisplay(1,0,true)==0); app.m_inSizeMove=false;
 CHECK(app.PreviewDisplay(1,0,true)==1);
 CHECK(!(GetWindowLongW(app.m_hWnd,GWL_STYLE)&WS_CAPTION));
 CHECK(app.m_displayDeadline==15100 && app.m_pySystem.saves==0);
 CHECK(app.CancelDisplay()); GetWindowRect(app.m_hWnd,&after);
 CHECK(EqualRect(&before,&after) && (GetWindowLongW(app.m_hWnd,GWL_STYLE)&WS_CAPTION));
 CHECK(!app.m_displayDeadline && app.m_dwWidth==1024);
 CHECK(app.CancelDisplay());
 CHECK(app.PreviewDisplay(1,0,true)==1);
 now=15100; CHECK(!app.ConfirmDisplay());
 CHECK(!app.m_displayDeadline && app.m_pySystem.saves==0);
 now=20000; CHECK(app.PreviewDisplay(1,0,true)==1);
 app.m_pySystem.saveOK=false; CHECK(!app.ConfirmDisplay());
 CHECK(app.m_pySystem.config.displayMode==0 && !app.m_displayDeadline && !app.m_displayFatal);
 app.m_pySystem.saveOK=true;
 CHECK(app.PreviewDisplay(1,0,true)==1);
 app.m_pySystem.config.scene=7;
 CHECK(app.ConfirmDisplay());
 CHECK(app.m_pySystem.config.displayMode==1 && app.m_pySystem.config.scene==7);
 CHECK(app.m_pySystem.config.width==1024); // borderless must preserve window restore size
 CHECK(!app.m_displayDeadline);
 CHECK(app.PreviewDisplay(0,0,true)==1); CHECK(app.ConfirmDisplay());
 CHECK(app.m_pySystem.config.width==1024);
 CHECK(app.PreviewDisplay(2,0,true)==2);
 const int restartCalls=app.m_grpDevice.calls;
 CHECK(app.CancelDisplay() && app.m_grpDevice.calls==restartCalls);
 app.m_displayTopologyChanged=true; CHECK(app.CheckDisplayTimeout());
 CHECK(app.m_pySystem.config.displayMode==0);
 app.m_grpDevice.next=window_resize::Result::RolledBack;
 CHECK(app.PreviewDisplay(1,0,true)==0 && !app.m_displayFatal);
 CHECK(app.PreviewDisplay(1,0,true)==1);
 app.m_grpDevice.next=window_resize::Result::Fatal;
 CHECK(!app.CancelDisplay() && app.m_displayFatal);
 const int calls=app.m_grpDevice.calls;
 CHECK(!app.CheckDisplayTimeout() && !app.ConfirmDisplay());
 CHECK(app.PreviewDisplay(1,0,true)==0 && app.m_grpDevice.calls==calls);
 DestroyWindow(app.m_hWnd);
}
"""
(Path(sys.argv[1])/'display_tests.cpp').write_text(prefix+source+tests,encoding='utf-8')

# Actual config layout and persistence functions, using an isolated temp directory.
import re
system=(root/'m2dev-client-src/src/UserInterface/PythonSystem.cpp').read_text(encoding='utf-8')
header=(root/'m2dev-client-src/src/UserInterface/PythonSystem.h').read_text(encoding='utf-8')
layout=header[header.index('typedef struct SConfig'):header.index('} TConfig;')+len('} TConfig;')]
def function(signature):
    start=system.index(signature); brace=system.index('{',start)
    masked=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"',lambda m:' '*len(m[0]),system)
    depth=0
    for end in range(brace,len(system)):
        if masked[end]=='{': depth+=1
        if masked[end]=='}':
            depth-=1
            if not depth: return system[start:end+1]
    raise RuntimeError(signature)
config=r"""
#include <windows.h>
#include <io.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include <fstream>
#include <string>
#define CHECK(v) do { if (!(v)) { fprintf(stderr,"CHECK failed at %d: %s\n",__LINE__,#v); std::abort(); } } while(false)
#define DEFAULT_VALUE_ALWAYS_SHOW_NAME 0
int g_iLoadingDelayTime=0;
struct CPythonSystem {
LAYOUT
TConfig m_Config{},m_OldConfig{};
void SetDefaultConfig(); bool LoadConfig(); bool SaveConfig();
};
FUNCTIONS
std::string contents() { std::ifstream in("config/metin2.cfg"); return {std::istreambuf_iterator<char>(in),{}}; }
int main() {
 char prior[MAX_PATH],temp[MAX_PATH],folder[MAX_PATH];
 CHECK(GetCurrentDirectoryA(MAX_PATH,prior)); CHECK(GetTempPathA(MAX_PATH,temp));
 CHECK(GetTempFileNameA(temp,"m2d",0,folder)); CHECK(DeleteFileA(folder));
 CHECK(CreateDirectoryA(folder,nullptr)); CHECK(SetCurrentDirectoryA(folder));
 CHECK(CreateDirectoryA("config",nullptr));
 CPythonSystem s; s.SetDefaultConfig();
 CHECK(!s.LoadConfig() && s.m_Config.displayMode==2);
 s.m_Config.displayMode=1; s.m_Config.bWindowed=true;
 strcpy_s(s.m_Config.displayMonitor,"\\\\.\\DISPLAY2");
 s.m_Config.displayX=-1200; s.m_Config.displayY=400; s.m_Config.displayCentered=false;
 s.m_Config.width=1280; s.m_Config.height=720;
 s.m_Config.uiScalePercent=125; s.m_Config.autoReconnect=true;
 CHECK(s.SaveConfig()); const auto original=contents();
 CPythonSystem loaded; loaded.SetDefaultConfig(); CHECK(loaded.LoadConfig());
 CHECK(loaded.m_Config.displayMode==1 && loaded.m_Config.bWindowed);
 CHECK(!strcmp(loaded.m_Config.displayMonitor,s.m_Config.displayMonitor));
 CHECK(loaded.m_Config.width==1280 && loaded.m_Config.displayX==-1200);
 CHECK(loaded.m_Config.uiScalePercent==125 && loaded.m_Config.autoReconnect);
 CHECK(loaded.m_Config.displayY==400 && !loaded.m_Config.displayCentered);
 CHECK(SetFileAttributesA("config/metin2.cfg",FILE_ATTRIBUTE_READONLY));
 s.m_Config.width=1600; CHECK(!s.SaveConfig()); CHECK(contents()==original);
 CHECK(SetFileAttributesA("config/metin2.cfg",FILE_ATTRIBUTE_NORMAL));
 { std::ofstream out("config/metin2.cfg"); out << "WINDOWED 1\n\nWIDTH 1\nHEIGHT 999999\nDISPLAY_MODE 999\nDISPLAY_X\nUI_SCALE 999999999999999999999\nAUTO_RECONNECT 2\n"; }
 CHECK(loaded.LoadConfig());
 CHECK(loaded.m_Config.displayMode==0 && loaded.m_Config.bWindowed);
 CHECK(loaded.m_Config.width==800 && loaded.m_Config.height==16384);
 CHECK(loaded.m_Config.displayX==-1200); // incomplete line must not reuse previous value
 CHECK(loaded.m_Config.uiScalePercent==100 && !loaded.m_Config.autoReconnect);
 CHECK(DeleteFileA("config/metin2.cfg")); CHECK(RemoveDirectoryA("config"));
 CHECK(SetCurrentDirectoryA(prior)); CHECK(RemoveDirectoryA(folder));
}
""".replace('LAYOUT',layout).replace('FUNCTIONS','\n'.join(function(s) for s in (
    'void CPythonSystem::SetDefaultConfig()', 'bool CPythonSystem::LoadConfig()', 'bool CPythonSystem::SaveConfig()')))
(Path(sys.argv[1])/'display_config_tests.cpp').write_text(config,encoding='utf-8')
