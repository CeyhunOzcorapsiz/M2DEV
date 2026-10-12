"""Exercise actual settings UI/state against native stubs, including failed saves."""
import ast
import os
from pathlib import Path
import sys
import tempfile
import types
from PIL import ImageFont
from check_modern_ui import ASSETS, Window, load, windows

sys.path.insert(0, str(ASSETS / 'root'))
FONT = ImageFont.truetype('C:/Windows/Fonts/tahoma.ttf', 12)
class NativeStub(Window):
    def GetText(self): return getattr(self, 'text', '')
    def SetFocus(self): self.focused=True
    def KillFocus(self): self.focused=False
    def Lock(self): self.locked=True
    def Unlock(self): self.locked=False
    def SetEscapeEvent(self, event): self.escapeEvent=event
    def Show(self): self.visible = True
    def Hide(self): self.visible = False
    def IsShow(self): return getattr(self, 'visible', False)
    def GetWidth(self): return self.size[0]
    def GetHeight(self): return self.size[1]
    def GetTextSize(self): return (round(FONT.getlength(getattr(self, 'text', ''))), 14)
    def UpdateRect(self): pass
    def SetColor(self, color): self.color = color
    def SetSliderPos(self, value): self.pos = value
    def GetSliderPos(self): return self.pos

clock = [100.0]
rtl = [False]
app = types.SimpleNamespace(ENABLE_MODERN_UI=True, IsRTL=lambda:rtl[0], GetTime=lambda:clock[0])
sys.modules['app'] = app
sys.modules['net'] = types.SimpleNamespace()
sys.modules['ui'] = types.SimpleNamespace(**{n: NativeStub for n in ('Window','Bar','Button','TextLine','EditLine','SliderBar','ScriptWindow')})
values = {'shadow':3,'fog':0,'camera':0,'music':.6,'sound':.7,'tiling':2,
          'chat':True,'names':False,'damage':True,'sales':True}
saveOK = [True]
persisted = []
def save():
    if saveOK[0]: persisted.append(dict(values))
    return saveOK[0]
setting = types.SimpleNamespace(SaveConfig=save,GetCurrentResolution=lambda:(1024,768,32),
                               GetCameraDistanceIndex=lambda:values['camera'],
                               SetCameraDistanceIndex=lambda v:values.update(camera=v),
                               GetSoftwareTilingSetting=lambda:values['tiling'],
                               SetSoftwareTilingSetting=lambda v:values.update(tiling=v))
for key, getter, setter in [('shadow','GetShadowLevel','SetShadowLevel'),('fog','GetFogLevel','SetFogLevel'),
                           ('music','GetMusicVolume','SetMusicVolume'),('sound','GetSoundVolume','SetSoundVolume'),
                           ('chat','IsViewChat','SetViewChatFlag'),('names','IsAlwaysShowName','SetAlwaysShowNameFlag'),
                           ('damage','IsShowDamage','SetShowDamageFlag'),('sales','IsShowSalesText','SetShowSalesTextFlag')]:
    setattr(setting,getter,lambda key=key:values[key])
    setattr(setting,setter,lambda v,key=key:values.update({key:v}))
sys.modules['systemSetting'] = setting
if '--features-on' in sys.argv:
    values.update(uiScale=100,reconnect=0)
    setting.GetUIScale=lambda:values['uiScale']
    setting.SetUIScale=lambda v:values.update(uiScale=v)
    setting.GetAutoReconnect=lambda:values['reconnect']
    setting.SetAutoReconnect=lambda v:values.update(reconnect=v)
    app.GetDisplaySettings=lambda:(0,0,1)
    app.GetDisplayMonitors=lambda:[('display',1920,1080,1)]
    app.GetDisplayResolutions=lambda mode,monitor: [(1920,1080)] if mode==1 else [(800,600),(1024,768),(1280,720)]
    app.GetGamepadState=lambda:None
    app.GetGamepadConnected=lambda:True
    sys.modules['net'].SendChannelTransfer=lambda *args:True
    app.PreviewDisplay=lambda *args:1
    app.CancelDisplay=lambda:True
    app.DisplayPreviewActive=lambda:True
    app.ConfirmDisplay=save
if '--channel-only' in sys.argv:
    values.update(reconnect=0)
    setting.GetAutoReconnect=lambda:values['reconnect']
    setting.SetAutoReconnect=lambda v:values.update(reconnect=v)
    sys.modules['net'].SendChannelTransfer=lambda *args:True
effects = []
sys.modules['snd'] = types.SimpleNamespace(SetMusicVolume=lambda v:effects.append(('music',v)),
    SetSoundVolume=lambda v:effects.append(('sound',v)),FadeOutMusic=lambda v:effects.append(('out',v)),
    FadeInMusic=lambda v:effects.append(('in',v)))
activeTiling = [False] # Configured CPU/GPU may differ until next login.
sys.modules['background'] = types.SimpleNamespace(IsSoftwareTiling=lambda:activeTiling[0],
    EnableSoftwareTiling=lambda v:values.update(tiling=1 if v else 2))
sys.modules['constInfo'] = types.SimpleNamespace(GET_CAMERA_MAX_DISTANCE_INDEX=lambda:values['camera'],
    SET_CAMERA_MAX_DISTANCE_INDEX=lambda v:values.update(camera=v))
sys.modules['uiPrivateShopBuilder'] = types.SimpleNamespace(UpdateADBoard=lambda:None)
modern = load('uimodern',ASSETS/'root/uimodern.py')
music=load('musicInfo',ASSETS/'root/musicinfo.py')
module = load('uiModernSettings',ASSETS/'root/uimodernsettings.py')
for isRTL in (False,True):
    rtl[0] = isRTL
    windows.clear()
    persisted.clear()
    dialog = module.SettingsDialog()
    dialog.Show()
    if '--channel-only' in sys.argv:
        assert len(dialog.tabs)==4 and module.SearchSettings('kanal')[0][1]==3
        assert not module.DISPLAY and module.CHANNEL
    original = dict(values)
    dialog.search.SetText('SIS MESAFESI'); dialog.OnUpdate()
    assert dialog.searchPanel.IsShow() and len(module.SearchSettings('SIS MESAFESI'))==1
    dialog.OpenSearchResult(0)
    assert dialog.currentTab==0 and not dialog.searchPanel.IsShow() and dialog.search.GetText()==''
    dialog.Profile('Yüksek')
    assert values == original and not persisted
    assert (dialog.pending['shadow'],dialog.pending['fog'],dialog.pending['camera']) == (4,2,1)
    assert dialog.pending['music'] == original['music']
    dialog.Preview(); assert values['camera']==1 and dialog.deadline is not None
    clock[0] += 16; dialog.OnUpdate()
    assert values == original and dialog.pending['camera']==1 and dialog.deadline is None
    dialog.Preview(); dialog.Change('music',.25)
    assert values == original and dialog.deadline is None
    dialog.Preview(); dialog.search.SetFocus(); dialog.search.escapeEvent(); assert values==original
    assert not dialog.search.focused # closing settings must release keyboard/IME ownership
    dialog.Show(); assert dialog.pending['camera']==original['camera']
    dialog.Profile('Düşük'); dialog.Change('tiling',0)
    saveOK[0]=False; dialog.Apply()
    assert values==original and dialog.saved['shadow']==original['shadow'] and 'Kaydedilemedi' in dialog.status.text
    saveOK[0]=True; dialog.Apply()
    assert values['shadow']==0 and values['tiling']==1 and persisted[-1]==values
    dialog.Close(); dialog.Show()
    assert dialog.pending['tiling']==0 # Read configured CPU, not still-active GPU.
    dialog.Change('shadow',5); dialog.Preview(); dialog.OnPressEscapeKey()
    assert values['shadow']==0
    dialog.Show(); dialog.sliders['music'].SetSliderPos(4); dialog.sliders['music'].event()
    assert dialog.pending['music']==1 and values['music'] != 1
    assert module.Volume(float('nan'))==0 and module.Volume(float('inf'))==0
    dialog.Revert(); dialog.Destroy(); assert dialog.deadline is None
    for w in windows:
        if w.parent is None: continue
        x,y=w.position; width,height=w.size; pw,ph=w.parent.size
        if w.visuals:
            assert x>=0 and y>=0 and x+width<=pw and y+height<=ph,(x,y,width,height,pw,ph)
        if hasattr(w,'text') and not w.visuals and w.text:
            measured=FONT.getlength(w.text)
            if pw: assert x+measured<=pw,(w.text,x,measured,pw)
    # Restore test baseline before next locale run.
    values.update(original)

if '--features-on' in sys.argv:
    dialog=module.SettingsDialog(); dialog.Show()
    baseline=dict(values); calls=[]
    app.PreviewDisplay=lambda *args:(calls.append(args) or 1)
    dialog.CycleResolution(1)
    assert dialog.pending['displayWidth']==1280 and dialog.pending['_resolutionDirty']
    dialog.Apply(); assert calls[-1][-2:]==(1280,720) and values==baseline
    dialog.OnPressEscapeKey(); assert values==baseline
    dialog.Show(); dialog.CycleResolution(1); dialog.Change('displayMode',1)
    assert not dialog.pending['_resolutionDirty']
    dialog.CycleResolution(1); assert not dialog.pending['_resolutionDirty']
    dialog.Close()
    controls=load('controlsettings',ASSETS/'root/controlsettings.py')
    panelModule=load('uicontrolsettings',ASSETS/'root/uicontrolsettings.py')
    for isRTL in (False,True):
        rtl[0]=isRTL; windows.clear()
        panel=panelModule.ControlsDialog(); panel.Show(); panel.OnUpdate()
        assert panel.locked and panel.device.text=='Gamepad bağlı'
        old=list(controls.store.value['keys'])
        panel.Cycle(0,1); assert panel.conflict and panel.pending['keys']==old
        panel.Swap(); assert panel.pending['keys'][:2]==old[1::-1]
        panel.TogglePad(); panel.OnPressEscapeKey()
        assert not panel.locked and not panel.focused and panel.pending['keys']==old
        assert controls.store.value['gamepad'] is False
        for w in windows:
            if w.parent is None: continue
            x,y=w.position; width,height=w.size; pw,ph=w.parent.size
            if w.visuals: assert 0<=x and 0<=y and x+width<=pw and y+height<=ph
            if hasattr(w,'text') and not w.visuals and w.text and pw:
                assert x+FONT.getlength(w.text)<=pw,(w.text,x,pw)

# Real modern music persistence: failed replace leaves previous selection intact.
sys.modules['uiSelectMusic']=types.SimpleNamespace(DEFAULT_THEMA='Tema')
cwd=Path.cwd()
testRoot = ASSETS.parents[1] / 'm2dev-client-src/build'
testRoot.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix='ui04-test-', dir=testRoot) as tmp:
    os.chdir(tmp)
    try:
        Path('BGM').mkdir()
        music.fieldMusic='old.mp3'; assert music.SaveLastPlayFieldMusic()
        replace=os.replace
        os.replace=lambda *args: (_ for _ in ()).throw(OSError('test failure'))
        try:
            dialog.ChangeMusic('new.mp3')
            assert music.fieldMusic=='old.mp3' and Path('BGM/lastplay.inf').read_text()=='old.mp3'
        finally: os.replace=replace
        dialog.ChangeMusic('new.mp3')
        assert music.fieldMusic=='new.mp3' and Path('BGM/lastplay.inf').read_text()=='new.mp3'
        dialog.ChangeMusic('Uçuş.mp3'); music.fieldMusic=''
        music.LoadLastPlayFieldMusic(); assert music.fieldMusic=='Uçuş.mp3'
    finally: os.chdir(cwd)

# Actual camera initialization reads persisted preference only with the flag on.
tree=ast.parse((ASSETS/'root/constinfo.py').read_text(encoding='utf-8'))
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='SET_DEFAULT_CAMERA_MAX_DISTANCE')
calls=[]; app.SetCameraMaxDistance=calls.append
scope={'app':app,'CAMERA_MAX_DISTANCE':2500.0,'CAMERA_MAX_DISTANCE_LIST':[2500.0,3500.0]}
exec(compile(ast.Module(body=[node],type_ignores=[]),'actual-camera','exec'),scope)
values['camera']=1; scope['SET_DEFAULT_CAMERA_MAX_DISTANCE'](); assert calls[-1]==3500.0
app.ENABLE_MODERN_UI=False; scope['CAMERA_MAX_DISTANCE']=2500.0
scope['SET_DEFAULT_CAMERA_MAX_DISTANCE'](); assert calls[-1]==2500.0
# Legacy OptionDialog body stays available when disabled; no modern module import.
legacy=ast.parse((ASSETS/'root/uisystemoption.py').read_text(encoding='utf-8'))
assert any(isinstance(n,ast.ClassDef) and n.name=='OptionDialog' for n in legacy.body)
gate=legacy.body[-1]; assert isinstance(gate,ast.If)
exec(compile(ast.Module(body=[gate],type_ignores=[]),'actual-flag-gate','exec'),{'app':app})

# Production menu must close an existing preview before opening the old game options.
menuTree=ast.parse((ASSETS/'root/uisystem.py').read_text(encoding='utf-8'))
menuNode=next(n for cls in menuTree.body if isinstance(cls,ast.ClassDef) for n in cls.body
              if isinstance(n,ast.FunctionDef) and n.name=='__ClickGameOptionButton')
scope={'app':app}; app.ENABLE_MODERN_UI=True
exec(compile(ast.Module(body=[menuNode],type_ignores=[]),'actual-menu','exec'),scope)
opened=[]
menu=types.SimpleNamespace(Close=lambda:None,systemOptionDlg=dialog,
    gameOptionDlg=types.SimpleNamespace(Show=lambda:opened.append(True)))
dialog.Show(); dialog.Profile('Yüksek'); baseline=dict(values); dialog.Preview()
scope['__ClickGameOptionButton'](menu)
assert values==baseline and opened and dialog.deadline is None
print('Staging, profiles, preview timeout/edit/close, failed save rollback, tiling reopen, volumes, music persistence, camera startup, bounds and legacy gate passed.')

if '--preview' in sys.argv:
    from PIL import Image, ImageDraw
    app.ENABLE_MODERN_UI=True; rtl[0]=False; windows.clear()
    preview=module.SettingsDialog(); preview.Show()
    canvas=Image.new('RGBA',(16+608*len(preview.tabs),600),(16,20,28,255))
    for tab in range(len(preview.tabs)):
        preview.SelectTab(tab)
        origin=(8+608*tab,30)
        draw=ImageDraw.Draw(canvas)
        draw.text((origin[0],8),('Grafik','Ses','Oyun','Ekran','Bağlantı')[tab]+' — native yerleşim referansı',font=FONT,fill='#F2EDE3')
        for w in windows:
            if not getattr(w,'visible',False): continue
            parents=[]; p=w.parent; hidden=False
            while p is not None:
                parents.append(p)
                if not getattr(p,'visible',False): hidden=True
                p=p.parent
            if hidden: continue
            x=origin[0]+w.position[0]+sum(p.position[0] for p in parents)
            y=origin[1]+w.position[1]+sum(p.position[1] for p in parents)
            width,height=w.size
            if w.visuals:
                path=w.visuals['default']
                if path.endswith('.tga'):
                    texture=Image.open(ASSETS/'ETC'/path.removeprefix('d:/')).convert('RGBA')
                    canvas.alpha_composite(texture,(x,y))
                    if hasattr(w,'text'):
                        draw.text((x+(width-FONT.getlength(w.text))/2,y+4),w.text,font=FONT,fill='#F2EDE3')
            elif hasattr(w,'text'):
                # The native title uses center alignment; all other labels are left aligned.
                if w is preview.titleName: x=origin[0]+300-round(FONT.getlength(w.text)/2)
                draw.text((x,y),w.text,font=FONT,fill='#F2EDE3')
            elif width and height and hasattr(w,'color'):
                color=w.color
                draw.rectangle((x,y,x+width-1,y+height-1),fill=((color>>16)&255,(color>>8)&255,color&255,255))
        # Sliders retain existing native assets; this is a layout reference, not a game screenshot.
        if tab==1:
            for key,slider in preview.sliders.items():
                x=origin[0]+16+180; y=origin[1]+74+slider.position[1]+5
                draw.rectangle((x,y,x+142,y+3),fill='#657286')
                cx=x+round(slider.pos*142)
                draw.rectangle((cx-3,y-3,cx+3,y+6),fill='#D2B46E')
    output=ASSETS.parents[1]/'docs/design/previews/settings-ui04.png'
    output.parent.mkdir(parents=True,exist_ok=True)
    canvas.convert('RGB').save(output)
    print(output)
