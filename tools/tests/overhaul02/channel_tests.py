"""Real stream request/callback and fresh-PID routing; no live socket claims."""
import ast
import importlib.util
from pathlib import Path
import sys
import types
import unittest
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'m2dev-client/assets/root'))
import channelsettings
app=types.SimpleNamespace(GetTime=lambda:100)
net=types.SimpleNamespace(SendChannelTransfer=lambda *v:True)
tree=ast.parse((root/'m2dev-client/assets/root/networkmodule.py').read_text(encoding='utf-8'))
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='MainStream')
selected={'RequestChannelChange','CheckChannelTimeout','OnChannelTransfer','ReconnectActive','OnAccountCharacterTable','SetGamePhase'}
cls.body=[n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name in selected]
scope={'net':net,'app':app}
exec(compile(ast.fix_missing_locations(ast.Module(body=[cls],type_ignores=[])),'production_channel','exec'),scope)
Stream=scope['MainStream']
class Tests(unittest.TestCase):
    def setUp(self):
        self.stream=Stream(); s=self.stream
        s.gamePID=72; s.id='name'; s.pwd='in-memory'; s.account_addr='auth'; s.account_port=11000
        s.channelPending=None; s.channelSequence=0; s.channelMessage=''; s.reconnector=None
        s.ChannelTargets=lambda:[(2,'CH2','game2',13000)]
        s.SetLoginPhase=lambda **kw:None
        self.sent=[]; self.opened=[]
        net.SendChannelTransfer=lambda *v:(self.sent.append(v) or True)
        app.GetTime=lambda:100
        sys.modules['uireconnect']=types.SimpleNamespace(ReconnectOverlay=lambda stream,pid:types.SimpleNamespace(
            pid=pid,state=types.SimpleNamespace(active=True),SetTitleName=lambda title:self.opened.append(title)))
    def test_realm_is_explicit_even_when_endpoints_are_equal(self):
        auth={'ip':'auth','port':11000}; channels={2:{'name':'CH2','ip':'same','tcp_port':13000}}
        catalog=types.SimpleNamespace(REGION_AUTH_SERVER_DICT={0:{1:auth,2:auth}},
                                     REGION_DICT={0:{1:{'channel':channels},2:{'channel':channels}}})
        self.assertFalse(channelsettings.Targets(self.stream,catalog))
        self.stream.channelRealm=(0,1); self.assertEqual(channelsettings.Targets(self.stream,catalog)[0][0],2)
        self.stream.account_port=999; self.assertFalse(channelsettings.Targets(self.stream,catalog))
    def test_ack_must_match_id_target_and_current_deadline(self):
        s=self.stream; self.assertTrue(s.RequestChannelChange(2)); request=s.channelPending
        s.OnChannelTransfer(request[0]+1,2,0); self.assertFalse(self.opened)
        s.OnChannelTransfer(request[0],3,0); self.assertFalse(self.opened)
        app.GetTime=lambda:103; s.OnChannelTransfer(request[0],2,0)
        self.assertFalse(self.opened); self.assertIsNone(s.channelPending)
    def test_denied_request_stays_in_game_and_no_duplicate_request(self):
        s=self.stream; self.assertTrue(s.RequestChannelChange(2)); self.assertFalse(s.RequestChannelChange(2))
        s.OnChannelTransfer(s.channelPending[0],2,4)
        self.assertFalse(self.opened); self.assertIn('Zindandan',s.channelMessage)
        self.assertEqual(len(self.sent),1)
    def test_accepted_uses_same_pid_and_fresh_auth_overlay_once(self):
        s=self.stream; self.assertTrue(s.RequestChannelChange(2)); sequence=s.channelPending[0]
        s.OnChannelTransfer(sequence,2,0); s.OnChannelTransfer(sequence,2,0)
        self.assertEqual(s.reconnector.pid,72); self.assertEqual((s.addr,s.port),('game2',13000))
        self.assertTrue(s.reconnector.channelTransfer); self.assertEqual(len(self.opened),1)
    def test_no_credentials_unknown_target_or_native_send_failure(self):
        s=self.stream; self.assertFalse(s.RequestChannelChange(3)); s.pwd=''
        self.assertFalse(s.RequestChannelChange(2)); s.pwd='in-memory'
        net.SendChannelTransfer=lambda *v:False
        self.assertFalse(s.RequestChannelChange(2)); self.assertIsNone(s.channelPending)
    def test_channel_routes_to_fresh_table_core_with_exact_pid(self):
        s=self.stream; self.assertTrue(s.RequestChannelChange(2)); s.OnChannelTransfer(s.channelPending[0],2,0)
        s.reconnectTableStage='select'; failures=[]; connects=[]
        s.reconnector.Failed=lambda **kw:failures.append(kw)
        net.ACCOUNT_CHARACTER_SLOT_ID=1; net.ACCOUNT_CHARACTER_SLOT_ADDR=2; net.ACCOUNT_CHARACTER_SLOT_PORT=3
        net.GetAccountCharacterSlotDataInteger=lambda slot,field:([0,72,0,0][slot] if field==1 else 14002)
        net.GetAccountCharacterSlotDataString=lambda slot,field:'target-map-core'
        net.ConnectReconnectGameServer=lambda *v:(connects.append(v) or True)
        s.OnAccountCharacterTable(); self.assertEqual(connects,[(1,72,'target-map-core',14002)])
        s.reconnectTableStage='loading'; net.GetAccountCharacterSlotDataInteger=lambda *v:99
        s.OnAccountCharacterTable(); self.assertEqual(failures,[{'fatal':True}])
    def test_channel_label_updates_only_after_game_entry_and_missing_catalog_is_safe(self):
        s=self.stream; self.assertTrue(s.RequestChannelChange(2)); s.OnChannelTransfer(s.channelPending[0],2,0)
        self.assertFalse(hasattr(s,'channelID'))
        s.channelRealm=(0,1); s.slot=1; labels=[]; phases=[]
        s.reconnector.Finish=lambda:None
        s.popupWindow=types.SimpleNamespace(Close=lambda:None)
        s.SetPhaseWindow=phases.append
        sys.modules['game']=types.SimpleNamespace(GameWindow=lambda stream:'game')
        sys.modules['serverInfo']=types.SimpleNamespace(REGION_DICT={0:{1:{'name':'M2DEV'}}})
        net.ACCOUNT_CHARACTER_SLOT_ID=1
        net.GetAccountCharacterSlotDataInteger=lambda *args:72
        net.SetServerInfo=labels.append
        s.SetGamePhase(); self.assertEqual(s.channelID,2)
        self.assertEqual(labels,['M2DEV, CH2']); self.assertEqual(phases,['game'])
        sys.modules['serverInfo'].REGION_DICT={}; s.SetGamePhase()
        self.assertEqual(len(phases),2)
if __name__=='__main__': unittest.main()
