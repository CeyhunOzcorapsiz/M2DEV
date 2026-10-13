"""Production account UI with native-widget fakes shared with material tests."""
from pathlib import Path
import importlib.util
import runpy
import sys
import types
root=Path(__file__).resolve().parents[3]
fixture=runpy.run_path(str(root/'tools/tests/material_storage/ui_tests.py'))
sys.modules['uimaterialstorage']=fixture['module']
sys.modules['uitooltip']=types.SimpleNamespace(ItemToolTip=fixture['Widget'])
calls=[]
sys.modules['net']=types.SimpleNamespace(SendAccountStorage=lambda *args:calls.append(args) or True)
spec=importlib.util.spec_from_file_location('account_ui',root/'m2dev-client/assets/root/uiaccountstorage.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
row=lambda identity,vnum,amount:(identity,vnum,amount,0,3,[-1,0,0],[(7,-123)]+[(0,0)]*6)
for size in ((1280,720),(640,480),(320,240)):
    fixture['screen'][0]=size;window=module.AccountWindow();window.Open()
    assert calls[-1]==(0,1,0,0,0) and window._busy and not window.amount.visible
    window.Receive(99,0,0,0,0,[]);assert window._busy
    window.Receive(1,0,0,120,1,[row(110,100,1),row(120,100,2)]);assert calls[-1]==(0,2,0,0,120)
    window.Receive(2,0,0,150,0,[row(150,150,3)]);assert len(window._catalog)==3 and not window._busy
    if window._narrow:window.SwitchView(1)
    window.search.SetText('150');window.ApplySearch();window.SelectLedger(0);assert window._vnum==150
    window.Withdraw();assert calls[-1]==(2,3,0,150,0)
    before=len(calls);window.Withdraw();assert len(calls)==before
    window.Close();assert not window.visible;window.Receive(3,2,0,0,0,[]);assert window._busy and calls[-1][0]==0
    window.Receive(4,0,0,0,0,[])
    if window._narrow:window.SwitchView(0)
    window.SelectBag(0);window.Deposit();assert calls[-1]==(1,5,179,0,0)
    window.Receive(5,1,3,0,0,[]);assert not window._busy
    for control in window._buttons+[window.amount,window.search]:
        if control.visible:assert control.position[0]+control.size[0]<=window.size[0] and control.position[1]+control.size[1]<=window.size[1]
    window.Destroy()
print('Production account UI: separate item identities, full search, stale/duplicate/close/rejection and narrow layouts passed')
