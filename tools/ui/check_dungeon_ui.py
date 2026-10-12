"""Real UI: correlated requests, no premature ready, filters, cooldown and travel."""
import sys
import ast
import types
from PIL import ImageFont
from check_modern_ui import ASSETS, Window, load, windows
sys.path.insert(0, str(ASSETS / "root"))

FONT = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 12)
class NativeStub(Window):
    def GetWidth(self): return self.size[0]
    def GetHeight(self): return self.size[1]
    def GetTextSize(self): return (round(FONT.getlength(getattr(self, "text", ""))), 14)
    def Show(self): self.visible=True
    def Hide(self): self.visible=False
    def IsShow(self): return getattr(self,"visible",False)
    def UpdateRect(self): pass
    def AddFlag(self, flag): self.flags=getattr(self,"flags",[])+[flag]
    def ArrangeSlot(self, start, nx, ny, sx, sy, *args): self.SetSize(nx*sx, ny*sy)
    def ClearSlot(self, index): self.slot=None
    def SetItemSlot(self, *args): self.slot=args
    def KillFocus(self): pass

class Tooltip(NativeStub):
    def HideToolTip(self): self.Hide()
    def SetItemToolTip(self, vnum): self.vnum=vnum; self.Show()

clock=[100.0]
sent=[]
chat=[]
app=types.SimpleNamespace(ENABLE_MODERN_UI=True,ENABLE_DUNGEON_INFO=True,IsRTL=lambda:False,GetTime=lambda:clock[0])
sys.modules["app"]=app
sys.modules["ui"]=types.SimpleNamespace(**{n:NativeStub for n in
    ("Window","Bar","TextLine","Button","EditLine","GridSlotWindow","BoardWithTitleBar")})
sys.modules["net"]=types.SimpleNamespace(SendDungeonJournal=lambda *args: sent.append(args) or True,
                                         SendChatPacket=lambda text:chat.append(text))
sys.modules["item"]=types.SimpleNamespace(SelectItem=lambda vnum:None,GetItemName=lambda:"Gerçek Bilet")
sys.modules["nonplayer"]=types.SimpleNamespace(GetMonsterName=lambda vnum:"Boss %d"%vnum)
sys.modules["uiToolTip"]=types.SimpleNamespace(ItemToolTip=Tooltip)
sys.modules["player"]=types.SimpleNamespace(LEVEL=1,GetStatus=lambda status:300)
sys.modules["chat"]=types.SimpleNamespace()
modern=load("uimodern",ASSETS/"root/uimodern.py")
module=load("uidungeoninfo",ASSETS/"root/uidungeoninfo.py")
window=module.DungeonInfoWindow()
assert not window.btnWarp.enabled
window.Open(); assert sent==[(0,0,1)] and not chat and not window.btnWarp.enabled
rows=[(i,"Sunucu Zindanı %d"%i,40,300,2,71095,2,3600,0,6000+i,0) for i in range(1,17)]
window.OnJournalResult(0,999,0,rows); assert not window.rows
def method(path, name):
    tree=ast.parse(path.read_text(encoding="utf-8"))
    node=next(n for cls in tree.body if isinstance(cls,ast.ClassDef) for n in cls.body
              if isinstance(n,ast.FunctionDef) and n.name==name)
    namespace={}
    exec(compile(ast.Module(body=[node],type_ignores=[]),"actual-callback","exec"),namespace)
    return namespace[name]
interface=types.SimpleNamespace(wndDungeonInfo=window)
interface.OnDungeonJournalResult=types.MethodType(method(ASSETS/"root/interfacemodule.py","OnDungeonJournalResult"),interface)
game=types.SimpleNamespace(interface=interface)
method(ASSETS/"root/game.py","BINARY_DungeonJournal")(game,0,1,0,rows)
assert module.SearchKey("ŞEYTAN KULESİ") == module.SearchKey("Seytan Kulesi")
assert len(window.rows)==16 and len(window.visibleIds)==10 and window.btnWarp.enabled
assert window.levelLabel.GetText()=="Seviye: 40 – 300"
assert window.ticketSlot.slot==(0,71095,2)
window.btnNext.event(); assert window.visibleIds==list(range(11,17))
window.tabs["boss"].event(); assert window.entryButtons[0][0].GetText().startswith("Boss ")
window.searchEdit.SetText("Boss 6016"); window.searchEdit.returnEvent()
assert window.visibleIds==[16] and window.selectedDungeon==16
window.btnWarp.event(); assert sent[-1]==(1,16,2) and not window.btnWarp.enabled
window.btnWarp.event(); assert len(sent)==2
window.OnJournalResult(1,2,4,[]); assert not window.rows and not window.btnWarp.enabled
window.searchEdit.SetText("")
window.Refresh(); sequence=sent[-1][2]
cdrow=(1,"Bekleyen zindan",40,300,0,0,0,3600,5,6001,2)
window.OnJournalResult(0,sequence,0,[cdrow])
assert not window.btnWarp.enabled and "00:00:05" in window.cooldownLabel.GetText()
clock[0]+=10; window.OnUpdate()
assert not window.btnWarp.enabled and "Yenile" in window.statusLabel.GetText()
window.filters["ready"].event(); assert window.visibleIds==[] and "Sonuç" in window.listStatus.GetText()
window.filters["all"].event()
window.Refresh(); old_sequence=sent[-1][2]
window.Close(); window.Open(); new_sequence=sent[-1][2]
assert new_sequence != old_sequence
window.OnJournalResult(0,old_sequence,0,rows); assert not window.rows
window.OnJournalResult(0,new_sequence,0,[])
assert "kaydı yok" in window.listStatus.GetText() and not window.btnWarp.enabled
window.Refresh(); clock[0]+=11; window.OnUpdate()
assert window.pending is None and not window.btnWarp.enabled and "yanıt vermedi" in window.serviceLabel.GetText()
window.Refresh(); sequence=sent[-1][2]
window.OnJournalResult(0,sequence,0,[rows[0],rows[0]])
assert not window.rows and "Geçersiz" in window.serviceLabel.GetText()
window.Refresh(); sequence=sent[-1][2]; window.OnJournalResult(0,sequence,0,[rows[0]])
clock[0]+=31; window.OnUpdate(); assert not window.btnWarp.enabled
# Read-only server rows must never enable travel even when all entry stats match.
window.Refresh(); sequence=sent[-1][2]
locked=list(rows[0]); locked[-1]=6
window.OnJournalResult(0,sequence,0,[tuple(locked)])
assert not window.btnWarp.enabled and "Giriş kapısı kapalı" in window.statusLabel.GetText()
app.ENABLE_DUNGEON_INFO=False
window.Refresh(); assert "Uyumlu" in window.serviceLabel.GetText() and not window.btnWarp.enabled
# Controls and static labels fit their actual parent bounds (including long Turkish labels).
for widget in windows:
    if widget.parent and widget.IsShow():
        x,y=widget.position
        if widget.visuals:
            assert x+widget.GetWidth() <= widget.parent.GetWidth()
            assert y+widget.GetHeight() <= widget.parent.GetHeight()
        if getattr(widget,"text","") and widget.parent in (window.cardPanel,window.listPanel,window):
            assert x+widget.GetTextSize()[0] <= widget.parent.GetWidth(), widget.text
app.ENABLE_MODERN_UI=False
load("uimodern",ASSETS/"root/uimodern.py")
legacy=load("uidungeoninfo",ASSETS/"root/uidungeoninfo.py").DungeonInfoWindow()
assert legacy.__class__.__module__=="uidungeoninfo_legacy"
legacy.Open(); assert chat==["/dungeon_info list"] and not legacy.btnWarp.enabled
legacy.UpdateDungeon(1,40,300,0,0,0,0,6001,0)
assert not legacy.btnWarp.enabled and "kapali" in legacy.statusLabel.GetText()
print("Typed request/reply, stale/empty/error states, filter/page/boss, cooldown expiry, travel gating, bounds and legacy flag mode passed.")
