"""Exercise production settings handlers: confirmation, expiry, save failure and close."""
from pathlib import Path
import runpy
import sys
import types
import unittest
root=Path(__file__).resolve().parents[3]
for name in ('app','net','ui','snd','systemSetting','background','constInfo','uimodern'):
    sys.modules[name]=types.ModuleType(name)
app=sys.modules['app']
app.PreviewDisplay=lambda *args: 1
app.GetTime=lambda: 100
app.active=False
app.DisplayPreviewActive=lambda: app.active
app.CancelDisplay=lambda: setattr(app,'active',False)
app.ConfirmDisplay=lambda: True
app.GetDisplayMonitors=lambda: [('display',1920,1080,1)]
system=sys.modules['systemSetting']
system.SaveConfig=lambda: True
class Board:
    def SetCenterPosition(self): pass
    def Hide(self): self.hidden=True
sys.modules['uimodern'].ModernBoardWithTitleBar=Board
ns=runpy.run_path(str(root/'m2dev-client/assets/root/uimodernsettings.py'))
Dialog=ns['SettingsDialog']
# Functions execute in run_path's globals dict; replace side effects there only.
globals_=Dialog.Apply.__globals__
class Label:
    def SetText(self,text): self.text=text
class Tests(unittest.TestCase):
    def setUp(self):
        self.d=Dialog.__new__(Dialog)
        self.d.saved=dict(displayMode=0,displayMonitor=0,displayCentered=1,_displayDirty=False,tiling=0)
        self.d.pending=dict(self.d.saved,displayMode=1)
        self.d.deadline=None; self.d.displayPreview=False; self.d.displayRestart=False
        self.d.musicListDlg=None; self.d.status=Label(); self.d.Render=lambda: None
        self.calls=[]; globals_['SetSettings']=lambda values,*args: self.calls.append(dict(values))
        app.active=False; app.GetTime=lambda: 100
        app.PreviewDisplay=lambda *args: (setattr(app,'active',True) or 1)
        app.ConfirmDisplay=lambda: (setattr(app,'active',False) or True)
    def test_apply_requires_second_click(self):
        self.d.Apply(); self.assertTrue(self.d.displayPreview)
        self.assertEqual(self.d.saved['displayMode'],0)
        self.d.Apply(); self.assertEqual(self.d.saved['displayMode'],1)
        self.assertIsNone(self.d.deadline)
    def test_failed_save_restores_scene(self):
        self.d.Preview(); app.ConfirmDisplay=lambda: (setattr(app,'active',False) or False)
        self.d.Apply(); self.assertEqual(self.calls[-1],self.d.saved)
        self.assertEqual(self.d.saved['displayMode'],0)
    def test_native_expiry_before_ui_tick(self):
        self.d.Preview(); app.active=False
        self.d.Apply(); self.assertEqual(self.d.saved['displayMode'],0)
        self.assertFalse(self.d.displayPreview)
        self.assertEqual(self.calls[-1],self.d.saved)
    def test_timer_and_escape(self):
        self.d.Preview(); app.GetTime=lambda: 116
        self.d.OnUpdate(); self.assertFalse(app.active)
        self.d.Preview(); self.assertTrue(self.d.OnPressEscapeKey())
        self.assertFalse(app.active); self.assertTrue(self.d.hidden)
        self.assertEqual(self.d.pending,self.d.saved)
    def test_selection_cancels_preview(self):
        self.d.Preview(); self.d.Change('displayMode',0)
        self.assertFalse(app.active); self.assertFalse(self.d.displayPreview)
    def test_restart_is_labelled(self):
        app.PreviewDisplay=lambda *args: (setattr(app,'active',True) or 2)
        self.d.Preview(); self.d.Apply()
        self.assertIn('yeniden başlat',self.d.status.text)
    def test_flag_off_retains_scene_apply(self):
        globals_['DISPLAY']=False
        try:
            app.ConfirmDisplay=lambda: self.fail('flag-off must not enter native display API')
            self.d.Apply()
            self.assertEqual(self.d.saved['displayMode'],1)
        finally:
            globals_['DISPLAY']=True
    def test_position_can_be_saved_again(self):
        self.d.pending=dict(self.d.saved,displayCentered=0)
        self.d.saved=dict(self.d.pending)
        self.d.SavePosition(); self.assertTrue(self.d.DisplayChanged())
        self.d.Apply(); self.d.Apply()
        self.assertFalse(self.d.pending['_displayDirty'])
    def test_search_handles_turkish_and_hides_unavailable_features(self):
        search=ns['SearchSettings']
        self.assertTrue(search('GOLGE'))
        self.assertTrue(search('sis mesafesi'))
        self.assertFalse(search('nonexistent-setting'))
        self.assertFalse(search('reconnect')) # feature API not present in this build
        self.assertFalse(search('ui ölçeği'))
        self.assertFalse(search('  '))
        self.assertEqual(search('GÖLGE'),search('go\u0308lge'))
        self.assertTrue(search('SİS MESAFESİ'))
    def test_search_imports_without_unavailable_embedded_extension(self):
        marker=object(); previous=sys.modules.get('unicodedata',marker)
        sys.modules['unicodedata']=None
        try:
            fresh=runpy.run_path(str(root/'m2dev-client/assets/root/uimodernsettings.py'))
            self.assertTrue(fresh['SearchSettings']('GÖLGE'))
        finally:
            if previous is marker: del sys.modules['unicodedata']
            else: sys.modules['unicodedata']=previous
    def test_preferences_do_not_save_on_preview_and_restore_on_save_failure(self):
        globals_['SCALE']=True; globals_['RECONNECT']=True
        native={ 'scale':100, 'reconnect':0 }
        system.SetUIScale=lambda value: native.update(scale=value)
        system.SetAutoReconnect=lambda value: native.update(reconnect=value)
        self.d.saved.update(uiScale=0,reconnect=0)
        self.d.pending.update(uiScale=2,reconnect=1)
        try:
            self.d.Preview()
            self.assertEqual(native,{'scale':100,'reconnect':0})
            app.ConfirmDisplay=lambda: False
            self.d.Apply()
            self.assertEqual(native,{'scale':100,'reconnect':0})
        finally:
            globals_['SCALE']=False; globals_['RECONNECT']=False
    def test_scale_requires_restart_after_successful_save(self):
        globals_['SCALE']=True
        self.d.saved.update(uiScale=0); self.d.pending=dict(self.d.saved,uiScale=1)
        system.SetUIScale=lambda value: None
        try:
            self.d.Apply()
            self.assertIn('UI ölçeği için oyunu yeniden başlat', self.d.status.text)
        finally:
            globals_['SCALE']=False
if __name__=='__main__': unittest.main()
