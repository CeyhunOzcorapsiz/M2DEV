"""Actual system layouts, atlas geometry, callbacks and procedural controls."""
import ast
import copy
import json
from pathlib import Path
import re
import sys
import types
from PIL import ImageFont
FONT = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 12)
from check_modern_ui import ASSETS, ROOT, Window, load, windows

# Windows imports can hide case mismatches; reject noncanonical module tokens.
for source in ASSETS.rglob('*.py'):
    assert not re.search(rb'\b(?:uiModern|uiModernSystemData)\b', source.read_bytes()), source

sys.path.insert(0,str(ASSETS/'root'))
class NativeStub(Window):
    def GetTextSize(self): return (int(FONT.getlength(getattr(self,"text","")) + 0.5), 14)
    def GetWidth(self): return self.size[0]
    def GetHeight(self): return self.size[1]
    def GetLocalPosition(self): return self.position
    def IsShow(self): return getattr(self,'visible',False)
    def Show(self): self.visible=True
    def Hide(self): self.visible=False
    def UpdateRect(self): pass
    def GetChild(self,name): return self.registry[name]
    def SAFE_SetEvent(self,event,*args): self.SetEvent(event,*args)
    def SetColor(self,color): self.color=color
    def LoadImage(self,path): self.size=(32,32)
    def _visual(self,state,path):
        if path.endswith('.sub'):
            asset=ASSETS/'ETC'/path.removeprefix('d:/')
            if asset.exists():
                data=asset.read_text(encoding='utf-8')
                rect={k:int(re.search(r'(?m)^'+k+r'\s+(\d+)',data)[1]) for k in ('left','top','right','bottom')}
                self.visuals[state]=path
                self.size=(rect['right']-rect['left'],rect['bottom']-rect['top']); return
        super()._visual(state,path)

class Text(str):
    def __call__(self,*args): return str(self)
class Constants(types.ModuleType):
    def __getattr__(self,name):
        if name.startswith('__'): raise AttributeError(name)
        if self.__name__ in ('item','player','app'): return 0
        return Text(name)
def nodes(layout):
    yield layout
    for child in layout.get('children',()): yield from nodes(child)
def geometry(layout):
    result=copy.deepcopy(layout)
    for n in nodes(result):
        for prop in ('type','image','default_image','over_image','down_image','disable_image','color','text_color'):
            n.pop(prop,None)
    return result
def script(path):
    data=path.read_bytes()
    try: return data.decode('utf-8')
    except UnicodeDecodeError: return data.decode('cp949')

paths=[ROOT/path for path in json.loads((ROOT/'docs/design/ui05-layouts.json').read_text())]
old={}; sent=[]; engine=[]
for flag in (False,True):
    for name in ('item','player','app','localeInfo','uiScriptLocale'):
        sys.modules[name]=Constants(name)
    app=sys.modules['app']; app.ENABLE_MODERN_UI=flag; app.IsRTL=lambda:False
    app.GetTime=lambda:100; app.GetFileList=lambda path:[]
    sys.modules['uiScriptLocale'].WINDOWS_PATH='d:/ymir work/ui/game/windows/'
    ui=types.SimpleNamespace(**{n:NativeStub for n in ('Window','Bar','TextLine','Button','ThinBoard','BoardWithTitleBar',
        'ScriptWindow','ImageBox','ExpandedImageBox','GridSlotWindow','EditLine','Line')})
    ui.__mem_func__=lambda method:method
    sys.modules['ui']=ui
    sys.modules['net']=types.SimpleNamespace(SendChatPacket=sent.append,
        SendStarMapSaveBuild=lambda n:sent.append(('save',n)))
    sys.modules['snd']=types.SimpleNamespace(PlaySound=lambda *args:None)
    sys.modules['chat']=types.SimpleNamespace(CHAT_TYPE_INFO=1,AppendChat=lambda *args:None)
    sys.modules['wndMgr']=types.SimpleNamespace(GetScreenWidth=lambda:1280,GetScreenHeight=lambda:720)
    sys.modules['uiToolTip']=types.SimpleNamespace(ToolTip=NativeStub,ItemToolTip=NativeStub)
    sys.modules['uiCommon']=types.SimpleNamespace(QuestionDialog=NativeStub)
    sys.modules['player'].SetLootFilterConfig=lambda *args:engine.append(args)
    sys.modules['item'].SelectItem=lambda vnum:None
    sys.modules['item'].GetIconImageFileName=lambda:'d:/icon/item/test.tga'
    sys.modules['item'].GetItemName=lambda:'Gerçek eşya'
    load('uimodernsystemdata',ASSETS/'root/uimodernsystemdata.py')
    modern=load('uimodern',ASSETS/'root/uimodern.py')
    for resolution in ((1024,768),(1280,720),(1920,1080)):
        for rtl in (False,True):
            app.IsRTL=lambda rtl=rtl:rtl
            for path in paths:
                scope={'SCREEN_WIDTH':resolution[0],'SCREEN_HEIGHT':resolution[1]}
                exec(compile(script(path),str(path),'exec'),scope)
                layout=scope['window']; key=(path,resolution,rtl)
                if not flag: old[key]=copy.deepcopy(layout)
                else:
                    assert geometry(layout)==geometry(old[key]),path
                    before={n.get('name'):n for n in nodes(old[key])}
                    for node in nodes(layout):
                        for prop in ('image','default_image','over_image','down_image','disable_image'):
                            image=node.get(prop,'')
                            if image.startswith(modern.ASSET_ROOT):
                                assert (ASSETS/'ETC'/image.removeprefix('d:/')).exists(),image
                        if node.get('default_image','').startswith(modern.ASSET_ROOT+'system_'):
                            first=NativeStub(); second=NativeStub()
                            first.SetUpVisual(before[node['name']]['default_image'])
                            second.SetUpVisual(node['default_image'])
                            assert first.size==second.size,(path,node['name'])
    app.IsRTL=lambda:False
    # Existing native Button loader must preserve toggle/radio states and event routes.
    tree=ast.parse((ASSETS/'root/ui.py').read_text(encoding='utf-8'))
    loader=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='PythonScriptLoader')
    method=next(n for n in loader.body if isinstance(n,ast.FunctionDef) and n.name=='LoadElementButton')
    scope={}; exec(compile(ast.Module(body=[method],type_ignores=[]),'actual-button-loader','exec'),scope)
    button=NativeStub(); result=[]
    record={'name':'AcceptButton','type':'button','text':'Kabul',
        'default_image':'d:/ymir work/ui/public/large_button_01.sub',
        'over_image':'d:/ymir work/ui/public/large_button_02.sub',
        'down_image':'d:/ymir work/ui/public/large_button_03.sub'}
    modern.ModernizeSystemLayout(record)
    scope['LoadElementButton'](types.SimpleNamespace(LoadDefaultData=lambda *args:None),button,record,None)
    button.SetEvent(lambda:result.append(True)); button.event(); button.Down(); button.SetUp()
    assert result==[True] and not button.down and len(button.visuals)==(4 if flag else 3)
    # Actual shared dialog classes, with native construction supplied by the stub.
    buttonLoader=scope['LoadElementButton']
    class ScriptLoader:
        def LoadScriptFile(self,root,path):
            path=ASSETS/'uiscript/uiscript'/Path(path).name.lower()
            state={'SCREEN_WIDTH':1280,'SCREEN_HEIGHT':720}
            exec(compile(script(path),str(path),'exec'),state)
            layout=state['window']; root.registry={}; root.SetSize(layout['width'],layout['height'])
            def create(record,parent):
                kind=record.get('type')
                classes={'modern_board':modern.ModernPanel,'modern_board_with_titlebar':modern.ModernBoardWithTitleBar,
                         'modern_titlebar':modern.ModernTitleBar, 'text':ui.TextLine}
                widget=classes.get(kind,NativeStub)(); widget.SetParent(parent)
                root.registry[record['name']]=widget
                widget.extraLines=[]
                if 'width' in record and 'height' in record: widget.SetSize(record['width'],record['height'])
                if kind in ('button','radio_button','toggle_button'):
                    buttonLoader(types.SimpleNamespace(LoadDefaultData=lambda *args:None),widget,record,parent)
                elif 'text' in record: widget.SetText(record['text'])
                widget.Show()
                for child in record.get('children',()): create(child,widget)
            for child in layout.get('children',()): create(child,root)
    ui.PythonScriptLoader=ScriptLoader
    commonTree=ast.parse((ASSETS/'root/uicommon.py').read_text(encoding='utf-8'))
    commonNodes=[n for n in commonTree.body if isinstance(n,ast.ClassDef) and n.name in ('PopupDialog','InputDialog','QuestionDialog')]
    commonScope={'ui':ui,'app':app,'uimodern':modern,'localeInfo':sys.modules['localeInfo'],'uiScriptLocale':sys.modules['uiScriptLocale']}
    exec(compile(ast.Module(body=commonNodes,type_ignores=[]),'actual-dialogs','exec'),commonScope)
    dialog=commonScope['QuestionDialog'](); callbacks=[]
    dialog.SetAcceptEvent(lambda:callbacks.append('accept')); dialog.SetCancelEvent(lambda:callbacks.append('cancel'))
    dialog.SetText('Onay'); dialog.Open(); dialog.acceptButton.event(); dialog.cancelButton.event()
    dialog.OnPressEscapeKey(); assert callbacks==['accept','cancel'] and not dialog.IsShow()
    popup=commonScope['PopupDialog'](); popup.SetAcceptEvent(lambda:callbacks.append('popup'))
    popup.Open(); popup.OnIMEReturn(); assert callbacks[-1]=='popup'
    entry=commonScope['InputDialog'](); entry.SetAcceptEvent(lambda:callbacks.append('input'))
    entry.SetCancelEvent(lambda:callbacks.append('input-cancel')); entry.Open()
    entry.acceptButton.event(); entry.cancelButton.event(); assert callbacks[-2:]==['input','input-cancel']
    # Instantiate the actual battlepass/loot classes; send existing requests only on explicit actions.
    battle=load('uibattlepass',ASSETS/'root/uibattlepass.py').BattlePassWindow()
    battle.Open(); assert sent[-1]=='/battle_pass info'
    battle.btnTabRewards.event(); assert battle.activeTab==1
    battle.UpdateSummary(2,3500,1,0,0); assert not battle.btnActivatePrem.enabled
    battle.UpdateMission(1,5,10,500); assert battle.missions[1]==(5,10,500)
    battle.OnPressEscapeKey(); assert not battle.IsShow()
    loot=load('uilootfilter',ASSETS/'root/uilootfilter.py').LootFilterWindow()
    loot.btnMaster.event(); assert loot.cfgEnabled
    loot.checkboxes['weapons']['btn'].event(); assert loot.checkboxes['weapons']['checked']
    loot.refineButtons[-1][1].event(); assert loot.cfgMinRefine==9 and engine[-1][-1]==9
    emblem=load('uiEmblem',ASSETS/'root/uiEmblem.py').EmblemWindow()
    emblem.tabButtons[1].event(); assert emblem.curTab==1
    star=load('uistarmap',ASSETS/'root/uistarmap.py').StarMapWindow()
    star.tabButtons[1].event(); assert star.curConstellation==1
    if flag:
        for win in (battle,loot,emblem):
            assert win.GetWidth()>0
    windows.clear()
print('27 shipped layouts at three resolutions/LTR/RTL: IDs/data/slot geometry and atlas button sizes preserved; real loader, battlepass, loot and emblem callbacks passed in both flag modes.')
