"""Extract production layout, picking, clipping and render routing."""
from pathlib import Path
import re
import sys
root = Path(__file__).resolve().parents[3]
source = (root/'m2dev-client-src/src/EterPythonLib/PythonWindowManager.cpp').read_text(encoding='utf-8')
def function(signature):
    start=source.index(signature); brace=source.index('{',start)
    masked=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"', lambda m:' '*len(m[0]), source)
    depth=0
    for end in range(brace,len(source)):
        if masked[end]=='{': depth+=1
        if masked[end]=='}':
            depth-=1
            if not depth: return source[start:end+1]
    raise ValueError(signature)
prefix=r'''
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <map>
#include <vector>
#include "EterPythonLib/UIScale.h"
#define CHECK(v) do { if (!(v)) std::abort(); } while(false)
struct RECT { long left,top,right,bottom; };
struct CPythonGraphic {
    long w=1920,h=1080; std::vector<long> widths;
    static CPythonGraphic& Instance() { static CPythonGraphic g; return g; }
    void SetInterfaceRenderState() { w=1920;h=1080; }
    void SetOrtho2D(long x,long y,float) { w=x;h=y; }
    float GetOrthoDepth() { return 1000; }
};
namespace UI {
struct CWindow {
    const char* name; long w=0,h=0; int updates=0;
    const char* GetName() { return name; }
    void SetSize(long x,long y) { w=x;h=y; }
    void UpdateRect() { ++updates; }
    void Render() { CPythonGraphic::Instance().widths.push_back(CPythonGraphic::Instance().w); }
};
struct CWindowManager {
    using TLayerContainer=std::map<int,CWindow*>;
    TLayerContainer m_LayerWindowMap; std::vector<CWindow*> m_LayerWindowList;
    CWindow* m_pRootWindow;
    long m_lWidth=0,m_lHeight=0,m_lMouseX=0,m_lMouseY=0;
    int m_iHres=1920,m_iVres=1080,m_uiScale=100; bool m_scaledUIRender=false;
    void SetUIScale(int); void SetScreenSize(long,long); void SetMousePosition(long,long);
    RECT PhysicalClip(RECT) const; void Render();
};
'''
functions='\n'.join(function(s) for s in ('void CWindowManager::SetUIScale(',
    'void CWindowManager::SetScreenSize(', 'void CWindowManager::SetMousePosition(',
    'RECT CWindowManager::PhysicalClip(', 'void CWindowManager::Render('))
tests=r'''
}
int main() {
    UI::CWindow game{"GAME"},ui{"UI"},root{"root"}; UI::CWindowManager m;
    m.m_LayerWindowMap={{0,&game},{1,&ui}}; m.m_LayerWindowList={&game,&ui}; m.m_pRootWindow=&root;
    for (int percent: {100,125,150}) {
        m.SetUIScale(percent); m.SetScreenSize(1920,1080);
#ifdef ENABLE_UI_SCALE
        CHECK(m.m_lWidth==1920*100/percent && m.m_lHeight==1080*100/percent);
#else
        CHECK(m.m_lWidth==1920 && m.m_lHeight==1080);
#endif
        CHECK(ui.w==m.m_lWidth && ui.h==m.m_lHeight);
        m.SetMousePosition(960,540); CHECK(m.m_lMouseX==m.m_lWidth/2 && m.m_lMouseY==m.m_lHeight/2);
        // The clipping rectangle must contain the physical cursor at every scale.
        const long x=m.m_lMouseX,y=m.m_lMouseY;
        m.m_scaledUIRender=true;
        const auto clip=m.PhysicalClip({x-16,y-16,x+16,y+16});
        CHECK(clip.left<=960 && clip.right>960 && clip.top<=540 && clip.bottom>540);
        CHECK(m.PhysicalClip({-500,-500,999999,999999}).right==1920);
        m.m_scaledUIRender=false; CHECK(m.PhysicalClip({10,20,30,40}).right==30);
        auto& graphic=CPythonGraphic::Instance(); graphic.widths.clear(); m.Render();
#ifdef ENABLE_UI_SCALE
        CHECK(graphic.widths.size()==2 && graphic.widths[0]==1920 && graphic.widths[1]==m.m_lWidth);
#else
        CHECK(graphic.widths.size()==1);
#endif
    }
    m.SetUIScale(150); m.SetScreenSize(800,600); CHECK(m.m_lWidth==800 && m.m_lHeight==600);
    m.SetUIScale(999); m.SetScreenSize(1920,1080); CHECK(m.m_lWidth==1920);
    CHECK(ui_scale::Map(16384,16384,16384)==16384); // 32-bit intermediate overflow regression
    CHECK(ui_scale::Map(-125,1250,1000)==-100);
    CHECK(ui_scale::Edge(11,100,125,false)==13 && ui_scale::Edge(11,100,125,true)==14);
}
'''
(Path(sys.argv[1])/'scale_tests.cpp').write_text(prefix+functions+tests,encoding='utf-8')
