"""Production UI flow with fake native widgets/transport, including narrow viewports."""
import importlib.util
from pathlib import Path
import sys
import types
root=Path(__file__).resolve().parents[3]
class Widget:
    def __init__(self,*args):self.text='';self.visible=False;self.enabled=True;self.position=(0,0);self.size=(0,0)
    def SetParent(self,parent):self.parent=parent
    def SetPosition(self,*pos):self.position=pos
    def SetSize(self,*size):self.size=size
    def SetText(self,text):self.text=text
    def GetText(self):return self.text
    def Show(self):self.visible=True
    def Hide(self):self.visible=False
    def IsShow(self):return self.visible
    def Enable(self):self.enabled=True
    def Disable(self):self.enabled=False
    def SetEvent(self,event):self.event=event
    def SetSelected(self,value):self.selected=value
    def __getattr__(self,name):
        if name.startswith('__'):raise AttributeError(name)
        return lambda *args:None
def button(**options):
    value=Widget();value.size=({'large':112,'middle':96,'compact':72}[options.get('size','large')],24);return value
sys.modules['ui']=types.SimpleNamespace(EditLine=Widget,TextLine=Widget,__mem_func__=lambda f:f)
sys.modules['uimodern']=types.SimpleNamespace(SystemBoardClass=lambda:Widget,CreateButton=button,FitText=lambda text,width:text[:13],SetBoundedLabel=lambda label,text,width:label.SetText(text))
selected=[0]
sys.modules['item']=types.SimpleNamespace(SelectItem=lambda vnum:selected.__setitem__(0,vnum),GetItemName=lambda:'malzeme_'+str(selected[0]),
    GetItemType=lambda:5,ITEM_TYPE_MATERIAL=5,ITEM_TYPE_RESOURCE=14)
bag={179:100}
sys.modules['player']=types.SimpleNamespace(INVENTORY_PAGE_SIZE=45,INVENTORY_PAGE_COUNT=4,GetItemIndex=lambda cell:bag.get(cell,0),GetItemCount=lambda cell:10 if cell in bag else 0)
calls=[]
sys.modules['net']=types.SimpleNamespace(SendMaterialStorage=lambda *args:calls.append(args) or True)
sys.modules['app']=types.SimpleNamespace(ENABLE_MATERIAL_STORAGE=True,GetTime=lambda:0)
screen=[(1280,720)]
sys.modules['wndMgr']=types.SimpleNamespace(GetScreenWidth=lambda:screen[0][0],GetScreenHeight=lambda:screen[0][1])
spec=importlib.util.spec_from_file_location('material_ui',root/'m2dev-client/assets/root/uimaterialstorage.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
for size in ((1280,720),(640,480),(320,240)):
    screen[0]=size;window=module.MaterialWindow();window.Open()
    assert window._busy and calls[-1]==(0,1,0,0,0,0)
    window.Receive(999,0,0,0,0,0,[]) # stale callback cannot unlock/replace a pending read
    assert window._busy
    window.Receive(1,0,0,0,120,1,[(100,2**32-1),(120,10)])
    assert calls[-1]==(0,2,0,0,0,120) and window._busy
    window.Receive(2,0,0,0,150,0,[(150,7)])
    assert not window._busy and len(window._catalog)==3
    if window._narrow:
        window.SwitchView(1);assert not any(b.visible for b in window._left)
    window.search.SetText('150');window.ApplySearch();assert window._visibleLedger()==[(150,7)]
    window.SelectLedger(0);window.amount.SetText('201');before=len(calls);window.Withdraw();assert len(calls)==before
    window.amount.SetText('7');window.Withdraw();assert calls[-1][0:5]==(2,3,0,150,7)
    window.Withdraw();assert len(calls)==before+1 # duplicate click is suppressed while pending
    window.Close();assert not window.IsShow() # closing does not refund/cancel a committed request
    window.Receive(3,2,0,0,0,0,[]);assert calls[-1][0]==0 and window._busy
    window.Receive(4,0,0,0,0,0,[]);assert not window._busy
    if window._narrow:window.SwitchView(0)
    window.SelectBag(0);window.Deposit();assert calls[-1]==(1,5,179,0,0,0)
    window.Receive(5,1,3,0,0,0,[]);assert not window._busy and 'aktarılamıyor' in window.status.text
    # All actionable controls fit narrow logical resolutions (hidden alternate view excluded).
    assert window.position[0]>=0 and window.position[1]>=0 and window.size[0]<=size[0] and window.size[1]<=size[1]
    for control in window._buttons+[window.amount,window.search]:
        if control.visible:assert control.position[0]+control.size[0]<=window.size[0] and control.position[1]+control.size[1]<=window.size[1],(size,control.position,control.size)
    window.Destroy()
window=module.MaterialWindow();window.Open();window.Receive(1,0,0,0,0,1,[])
assert not window._busy and 'geçersiz' in window.status.text
module.net=types.SimpleNamespace();window._busy=False;assert not window._send(0)
print('Production material UI: paging/full search, stale callbacks, busy/rejection/close and 1280/640/320 layouts passed')
