"""Exercise production conflict decisions, atomic persistence and input lifetimes."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

root=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('controls',root/'m2dev-client/assets/root/controlsettings.py')
controls=importlib.util.module_from_spec(spec)
spec.loader.exec_module(controls)

class ControlsTests(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path=Path(self.folder.name)/'controls.json'
        self.store=controls.Store(self.path)
        self.value=dict(self.store.value,keys=list(self.store.value['keys']))
        self.presses=[]; self.releases=[]; self.keyboard=set()
        self.router=controls.Router(lambda *v:self.presses.append(v),self.releases.append,
                                    lambda v:v in self.keyboard,self.store)
    def enable(self):
        self.value['gamepad']=True; self.assertTrue(self.store.Save(self.value))
        self.router.Tick((0,0,0,0,0),True)
    def test_conflict_requires_explicit_swap(self):
        before=list(self.value['keys']); key=before[1]
        self.assertFalse(controls.Assign(self.value,0,key))
        self.assertEqual(self.value['keys'],before)
        self.assertTrue(controls.Assign(self.value,0,key,swap=True))
        self.assertEqual(self.value['keys'][:2],[before[1],before[0]])
        self.assertTrue(controls.Validate(self.value))
    def test_free_key_suppresses_former_default_without_double_action(self):
        self.assertTrue(controls.Assign(self.value,0,0x25))
        self.assertTrue(self.store.Save(self.value))
        self.assertTrue(self.router.Key(0x25)); self.assertEqual(self.presses,[('ui',0)])
        self.assertTrue(self.router.Key(0x17)); self.assertEqual(len(self.presses),1)
        self.assertFalse(self.router.Key(0x11)) # movement never intercepted
    def test_invalid_bindings_never_save(self):
        for keys in ([1]*6,[0x17]*6,[True]*6,[],[999]*6):
            self.assertFalse(self.store.Save(dict(self.value,keys=keys)))
        self.assertFalse(self.store.Save(dict(self.value,gamepad=1)))
        self.assertFalse(self.path.exists())
    def test_atomic_failure_preserves_disk_memory_and_cleans_temporary(self):
        self.assertTrue(self.store.Save(self.value)); old=self.path.read_bytes()
        updated=dict(self.value,gamepad=True)
        with patch.object(controls.os,'replace',side_effect=OSError('denied')):
            self.assertFalse(self.store.Save(updated))
        self.assertEqual(self.path.read_bytes(),old); self.assertFalse(self.store.value['gamepad'])
        self.assertEqual(list(Path(self.folder.name).iterdir()),[self.path])
    def test_round_trip_and_malformed_file_fallback(self):
        self.assertTrue(self.store.Save(dict(self.value,gamepad=True)))
        self.assertTrue(controls.Store(self.path).value['gamepad'])
        for text in ('{}','broken','x'*4097,'{"version":1,"keys":[1],"gamepad":true}'):
            self.path.write_text(text)
            self.assertEqual(controls.Store(self.path).value,controls.DEFAULTS)
    def test_off_and_unplug_release_held_input(self):
        self.enable(); self.router.Tick((0x1000,16000,0,0,0),True)
        self.assertEqual(self.router.held,{'attack','right'})
        self.router.Tick(None,True)
        self.assertEqual(set(self.releases),{'attack','right'}); self.assertFalse(self.router.armed)
    def test_focus_loss_requires_neutral_before_reentry(self):
        self.enable(); self.router.Tick((0x1000,0,16000,0,0),True)
        self.router.Tick((0x1000,0,16000,0,0),False); count=len(self.presses)
        self.router.Tick((0x1000,0,16000,0,0),True); self.assertEqual(len(self.presses),count)
        self.router.Tick((0,0,0,0,0),True); self.router.Tick((0x1000,0,0,0,0),True)
        self.assertIn(('attack',),self.presses[count:])
    def test_button_edges_fire_once_and_dead_zone_does_not_move(self):
        self.enable()
        for _ in range(60): self.router.Tick((0x10,7900,-7900,0,0),True)
        self.assertEqual(self.presses,[('ui',0)]); self.assertFalse(self.router.held)
    def test_pad_release_does_not_cancel_keyboard_hold(self):
        self.enable(); self.router.Tick((0,16000,0,0,0),True); self.keyboard.add('right')
        self.router.Tick((0,0,0,0,0),True); self.assertNotIn('right',self.releases)
    def test_settings_change_requires_neutral_and_pad_is_off_by_default(self):
        self.router.Tick((0x1000,16000,0,0,0),True); self.assertFalse(self.presses)
        self.enable(); self.router.Tick((0x1000,16000,0,0,0),True)
        self.assertTrue(self.store.Save(self.value)); count=len(self.presses)
        self.router.Tick((0x1000,16000,0,0,0),True); self.assertEqual(len(self.presses),count)

if __name__=='__main__': unittest.main()
