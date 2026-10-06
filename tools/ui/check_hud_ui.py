"""HUD layout/protocol preservation and real target/gauge/quest regressions.

Native-window stub and Tahoma measurements; not a live game rendering test.
"""
import ast
import copy
import struct
import sys
import types
from PIL import ImageFont
from check_modern_ui import ASSETS, Window, load

FONT = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 12)
class NativeStub(Window):
    def GetWidth(self): return self.size[0]
    def GetHeight(self): return self.size[1]
    def GetTextSize(self): return (round(FONT.getlength(getattr(self, "text", ""))), 14)
    def Show(self): self.visible = True
    def Hide(self): self.visible = False
    def IsShow(self): return getattr(self, "visible", False)
    def IsRTL(self): return False
    def AddFlag(self, flag): self.flags = getattr(self, "flags", []) + [flag]
    def SAFE_SetEvent(self, event): self.SetEvent(event)
    def CallEvent(self):
        if self.event: self.event()
    def MakeGauge(self, width, color): self.SetSize(width, 7)
    def SetPercentage(self, current, maximum): self.ratio = (current, maximum)
    def MakeTitleBar(self, width, color): self.SetSize(width, 23)
    def UpdateRect(self): pass

class Constants(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"): raise AttributeError(name)
        return name

def nodes(layout):
    yield layout
    for child in layout.get("children", ()):
        yield from nodes(child)

def comparable(layout):
    result = copy.deepcopy(layout)
    for node in nodes(result):
        for field in ("type", "image", "images", "color"):
            node.pop(field, None)
    return result

paths=[]
for directory in ("uiscript/uiscript", "locale/locale/ae/ui"):
    for name in ("taskbar.py", "taskbar_easter.py", "taskbar_haloween.py", "taskbar_valentine.py",
                 "minimap.py", "expandedtaskbar.py", "atlaswindow.py", "partymemberinfoboard.py", "questdialog.py"):
        path=ASSETS / directory / name
        if path.exists(): paths.append(path)
assert len(paths) == 15
sizes = {"hud_base": (256,37), "hud_gauge_board": (158,47), "hud_hp": (95,11),
         "hud_sp": (95,11), "hud_st": (95,6), "minimap_frame": (136,137)}
for name, size in sizes.items():
    data=(ASSETS / "ETC/ymir work/ui/modern" / (name + ".tga")).read_bytes()
    assert struct.unpack_from("<HH",data,12) == size
    assert data[2] == 2 and data[16:18] == bytes((32,0x28))
    assert len(data) == 18 + size[0]*size[1]*4
    if name == "minimap_frame":
        assert data[18+(69*136+68)*4+3] == 0  # Native map is visible through the ring.
        assert data[18+(69*136+1)*4+3] > 0

original={}
for flag in (False,True):
    app=types.SimpleNamespace(ENABLE_MODERN_UI=flag, IsRTL=lambda: False,
                             ENABLE_DRAGON_SOUL_SYSTEM=True)
    sys.modules["app"]=app
    ui=types.SimpleNamespace(**{n:NativeStub for n in ("Window","Bar","TextLine","Button","ThinBoard","Gauge")})
    ui.__mem_func__=lambda fn:fn
    sys.modules["ui"]=ui
    sys.modules["uiScriptLocale"]=Constants("uiScriptLocale")
    modern=load("uimodern",ASSETS / "root/uimodern.py")
    for resolution in ((1024,768),(1280,720),(1920,1080)):
        for path in paths:
            ns=dict(SCREEN_WIDTH=resolution[0],SCREEN_HEIGHT=resolution[1])
            exec(compile(path.read_text(encoding="utf-8"),str(path),"exec"),ns)
            layout=ns["window"]
            key=(path,resolution)
            if not flag: original[key]=copy.deepcopy(layout)
            else:
                assert comparable(layout) == comparable(original[key]), key
                before=list(nodes(original[key]))
                for index,node in enumerate(nodes(layout)):
                    if "images" in node: assert len(node["images"]) == len(before[index]["images"])
                    for field in ("image","default_image","over_image","down_image"):
                        value=node.get(field,"")
                        if value.startswith(modern.ASSET_ROOT):
                            assert (ASSETS / "ETC" / value.removeprefix("d:/")).is_file()
                    # Keep existing icons/buttons and map/control/slot geometry.
                    if before[index].get("type") in ("button","radio_button"):
                        assert node == before[index]
    if flag:
        gauge=modern.CreateGauge(); gauge.MakeGauge(84,"red")
        for current,maximum,expected in ((0,100,0),(50,100,42),(120,100,84),(-20,100,0),(50,0,0),(2**40,2**41,42)):
            gauge.SetPercentage(current,maximum)
            assert gauge._fill.GetWidth() == expected
            assert gauge._fill.IsShow() == (expected > 0)
        assert all("not_pick" in bar.flags for bar in (gauge._track,gauge._fill))
        panel=modern.ModernPanel(); panel.HideInternal()
        assert not panel._surface.IsShow()
        panel.ShowInternal(); assert panel._surface.IsShow()

    loader_tree=ast.parse((ASSETS / "root/ui.py").read_text(encoding="utf-8"))
    loader_node=next(n for n in loader_tree.body if isinstance(n,ast.ClassDef) and n.name=="PythonScriptLoader")
    screen=types.SimpleNamespace(GetScreenWidth=lambda:1024,GetScreenHeight=lambda:768)
    loader_ns={"app":app,"wndMgr":screen,"Gauge":NativeStub}
    exec(compile(ast.Module(body=[loader_node],type_ignores=[]),"loader-production","exec"),loader_ns)
    loader=loader_ns["PythonScriptLoader"]()
    parent=NativeStub(); parent.SetSize(106,36)
    loader.LoadChildren(parent,{"children":({"name":"Gauge","type":"modern_gauge",
                         "x":22,"y":17,"width":84,"color":"red","style":("not_pick",)},)})
    assert parent.Children[0].GetWidth()==84
    assert isinstance(parent.Children[0],modern.ModernGauge if flag else NativeStub)

    target_tree=ast.parse((ASSETS / "root/uitarget.py").read_text(encoding="utf-8"))
    target_node=next(n for n in target_tree.body if isinstance(n,ast.ClassDef) and n.name=="TargetBoard")
    calls=[]
    screen_width=[1024]
    ns={"ui":ui,"uimodern":modern,"app":app,"TargetPanel":modern.ModernPanel if flag else NativeStub,
        "localeInfo":Constants("localeInfo"),"wndMgr":types.SimpleNamespace(GetScreenWidth=lambda:screen_width[0]),
        "player":types.SimpleNamespace(ClearTarget=lambda:calls.append("clear"))}
    exec(compile(ast.Module(body=[target_node],type_ignores=[]),"target-production","exec"),ns)
    target=ns["TargetBoard"]()
    for rtl in (False,True):
        app.IsRTL=lambda:rtl
        for screen_width[0] in (320,1024,1280,1920):
            target.ResetTargetBoard()
            full_name="Lv.300 Kadim Taş Muhafızı "*10
            target.SetTargetName(full_name)
            target.SetHP(50)
            assert target.GetTargetName() == full_name  # Data remains untruncated.
            if flag:
                assert target.GetWidth() <= screen_width[0]-32
                assert target.position[0] >= 0
                assert target.name.GetTextSize()[0] <= target.GetWidth()-55
                assert target.hpGauge.position[0]+target.hpGauge.GetWidth() < target.hpText.position[0]
                assert target.hpText.GetText() == "50%"
                target.SetHP(-10); assert target.hpText.GetText()=="0%"
                target.SetHP(500); assert target.hpText.GetText()=="100%"
                target.ResetTargetBoard()
                assert not target.hpText.IsShow() and target.closeButton.position==(30,13)
    if flag:
        screen_width[0]=1920
        target.SetTargetName(full_name); target.SetHP(50)
        for width in (320,1280,1024):
            screen_width[0]=width
            target.OnUpdate()
            assert target.GetWidth() <= width-32 and target.position[0] >= 0
            assert target.hpGauge.percentage == 0.5
    target.closeButton.event(); assert calls == ["clear"]
    quest_tree=ast.parse((ASSETS / "root/uiquest.py").read_text(encoding="utf-8"))
    quest_node=next(n for n in quest_tree.body if isinstance(n,ast.ClassDef) and n.name=="BarButton")
    ns={"ui":ui,"uimodern":modern}
    exec(compile(ast.Module(body=[quest_node],type_ignores=[]),"quest-production","exec"),ns)
    button=ns["BarButton"]()
    assert button.colortable == ((modern.COLORS["panel"],0xFF192231,0xFF354255) if flag else (0x40999999,0x40aaaacc,0x40ddddff))
    choices=[]
    button.SetEvent(lambda:choices.append("answer"))
    button.DownEvent(); button.ShowToolTip(); button.CallEvent()
    assert choices==["answer"] and button.state==button.UP
    party_tree=ast.parse((ASSETS / "root/uiparty.py").read_text(encoding="utf-8"))
    party=next(n for n in party_tree.body if isinstance(n,ast.ClassDef) and n.name=="PartyMemberInfoBoard")
    methods=[n for n in party.body if isinstance(n,ast.FunctionDef) and n.name in ("SetCharacterName","GetCharacterName")]
    party_ns={"uimodern":modern}
    exec(compile(ast.Module(body=methods,type_ignores=[]),"party-production","exec"),party_ns)
    member=types.SimpleNamespace(nameTextLine=NativeStub())
    full_name="ÇokUzunTürkçeKarakterAdı"
    party_ns["SetCharacterName"](member,full_name)
    assert party_ns["GetCharacterName"](member)==full_name
    if flag: assert member.nameTextLine.GetTextSize()[0] <= 79
print("15 HUD layouts across three resolutions: slots/icons/controls preserved; target bounds, HP limits, close/reset, gauge and quest modes passed.")
