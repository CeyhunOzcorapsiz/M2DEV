"""Account-wide material ledger. Physical cells and amounts are validated by game/db."""
import app
import ui
import item
import player
import net
import uimodern
import wndMgr

MESSAGES = ("Tamamlandı", "Şu an başka bir işlem var; kısa süre sonra tekrar deneyin.",
            "İstek geçersiz veya artık güncel değil.", "Bu malzeme aktarılamıyor; özel nitelik veya hesap kısıtı olabilir.",
            "Çantada yer yok veya depo sınırına ulaşıldı.", "Depoda yeterli malzeme yok.",
            "Depo bilgisi okunamadı; Yenile ile tekrar deneyin.", "İşlem doğrulanamadı; yeniden girişte kayıtlar kontrol edilecek.")

def Name(vnum):
    item.SelectItem(vnum)
    return item.GetItemName() or str(vnum)

class MaterialWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width=max(280,min(620,wndMgr.GetScreenWidth()-20))
        self._height=max(240,min(430,wndMgr.GetScreenHeight()-20))
        self._narrow=self._width<600
        self._view=0
        self._rowsPerPage=max(1,min(7,(self._height-220)//30))
        self.SetSize(self._width,self._height)
        self.SetTitleName("Malzeme Deposu")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0,(wndMgr.GetScreenWidth()-self._width)//2),max(0,(wndMgr.GetScreenHeight()-self._height)//2))
        self._sequence=0
        self._busy=False
        self._sentAt=0
        self._action=-1
        self._cursor=0
        self._catalog={}
        self._bag=[]
        self._bagPage=0
        self._ledgerPage=0
        self._cell=None
        self._vnum=None
        self._children=[]
        self._buttons=[]
        self._left=[]
        self._right=[]
        self._text(15,32,"Hesap genelinde paylaşılan malzemeler")
        self._leftControls=[];self._rightControls=[]
        right=15 if self._narrow else 278
        if self._narrow:
            self._button(15,55,"Çanta",lambda:self.SwitchView(0),"middle")
            self._button(122,55,"Depo",lambda:self.SwitchView(1),"middle")
        else:
            self._text(15,55,"Çantadaki yığınlar")
            self._text(right,55,"Depodaki malzemeler")
        self.search=ui.EditLine()
        self.search.SetParent(self)
        self.search.SetPosition(right,78)
        self.search.SetSize(self._width-110 if self._narrow else 240,20)
        self.search.SetMax(60)
        self.search.SetText("")
        self.search.SetReturnEvent(ui.__mem_func__(self.ApplySearch))
        self.search.Show()
        self._rightControls.extend([self.search,self._button(self._width-94,76,"Ara",self.ApplySearch,"compact")])
        for index in range(self._rowsPerPage):
            self._left.append(self._button(15,106+index*30,"",lambda row=index:self.SelectBag(row),"large"))
            label=self._text(136,109+index*30,""); self._children.append(label)
            self._left[-1].countLabel=label
            self._right.append(self._button(right,106+index*30,"",lambda row=index:self.SelectLedger(row),"large"))
            label=self._text(right+121,109+index*30,"");self._children.append(label)
            self._right[-1].countLabel=label
        paging=111+self._rowsPerPage*30
        self._leftControls.extend([self._button(15,paging,"Önceki",lambda:self.BagPage(-1),"middle"),
            self._button(122,paging,"Sonraki",lambda:self.BagPage(1),"middle")])
        self._rightControls.extend([self._button(right,paging,"Önceki",lambda:self.LedgerPage(-1),"middle"),
            self._button(right+107,paging,"Sonraki",lambda:self.LedgerPage(1),"middle")])
        actionY=paging+34
        self.deposit=self._button(15,actionY,"Yığın yatır",self.Deposit,"large",role="primary")
        self._leftControls.append(self.deposit)
        self.amount=ui.EditLine()
        self.amount.SetParent(self)
        self.amount.SetPosition(right,actionY+4)
        self.amount.SetSize(55,20)
        self.amount.SetMax(3)
        self.amount.SetNumberMode()
        self.amount.SetText("1")
        self.amount.Show()
        self.withdraw=self._button(right+63,actionY,"Çek (1–200)",self.Withdraw,"middle",role="primary")
        self._rightControls.extend([self.amount,self.withdraw])
        self._button(self._width-94,actionY,"Yenile",self.Refresh,"compact")
        self.status=self._text(15,actionY+38,"Malzemelerdeki özel nitelikler aktarılmaz; bu eşyalar kabul edilmez.")
        self.Hide()

    def _text(self,x,y,caption):
        label=ui.TextLine();label.SetParent(self);label.SetPosition(x,y);label.SetText(caption)
        label.AddFlag("not_pick");label.Show();self._children.append(label);return label

    def _button(self,x,y,caption,event,size,role="secondary"):
        button=uimodern.CreateButton(role=role,size=size);button.SetParent(self);button.SetPosition(x,y)
        button.SetText(caption);button.SetEvent(event);button.Show();self._buttons.append(button);return button

    def _send(self,action,cell=0,vnum=0,amount=0,cursor=0):
        if self._busy or self._sequence>=0xFFFFFFFF:return False
        self._sequence+=1;self._action=action;self._busy=True;self._sentAt=app.GetTime()
        if not hasattr(net,"SendMaterialStorage") or not net.SendMaterialStorage(action,self._sequence,cell,vnum,amount,cursor):
            self._busy=False;self._status("Oyun bağlantısı hazır değil.");self._enable();return False
        self._status("Kayıt doğrulanıyor…");self._enable();return True

    def _status(self,text):
        self.status.SetToolTipText(text) if hasattr(self.status,"SetToolTipText") else None
        uimodern.SetBoundedLabel(self.status,text,self._width-30)

    def _enable(self):
        for button in self._buttons:
            if self._busy:button.Disable()
            else:button.Enable()
        if self._cell is None:self.deposit.Disable()
        if self._vnum is None:self.withdraw.Disable()

    def Open(self):
        self.Show();self.SetTop()
        if not self._busy:self.Refresh()

    def Close(self):
        # A submitted transfer is resolved by game/db, never refunded by closing UI.
        self.Hide()

    def Destroy(self):
        self.Close();self._children=[];self._buttons=[];self._left=[];self._right=[];self._leftControls=[];self._rightControls=[]

    def Refresh(self):
        if self._busy:return
        self._catalog={};self._cursor=0;self._ledgerPage=0;self._vnum=None
        self._refreshBag();self._send(0)

    def _refreshBag(self):
        self._bag=[]
        for cell in range(player.INVENTORY_PAGE_SIZE*player.INVENTORY_PAGE_COUNT):
            vnum=player.GetItemIndex(cell)
            if not vnum:continue
            item.SelectItem(vnum)
            if item.GetItemType() in (item.ITEM_TYPE_MATERIAL,item.ITEM_TYPE_RESOURCE):
                self._bag.append((cell,vnum,player.GetItemCount(cell)))
        self._cell=None;self._bagPage=min(self._bagPage,max(0,(len(self._bag)-1)//self._rowsPerPage));self._draw()

    def _visibleLedger(self):
        search=self.search.GetText().strip().casefold()
        return sorted([(vnum,count) for vnum,count in self._catalog.items() if not search or search in Name(vnum).casefold() or search in str(vnum)],key=lambda row:Name(row[0]).casefold())

    def _draw(self):
        ledger=self._visibleLedger()
        self._ledgerPage=min(self._ledgerPage,max(0,(len(ledger)-1)//self._rowsPerPage))
        for buttons,rows,page in ((self._left,self._bag,self._bagPage),(self._right,ledger,self._ledgerPage)):
            for index,button in enumerate(buttons):
                offset=page*self._rowsPerPage+index
                if offset>=len(rows) or (self._narrow and self._view!=(0 if buttons is self._left else 1)):button.Hide();button.countLabel.Hide();continue
                row=rows[offset];vnum=row[1] if buttons is self._left else row[0];count=row[2] if buttons is self._left else row[1]
                caption=Name(vnum)
                button.SetText(uimodern.FitText(caption,106));button.SetToolTipText(caption)
                selected=(row[0]==self._cell) if buttons is self._left else (vnum==self._vnum)
                if hasattr(button,"SetSelected"):button.SetSelected(selected)
                button.countLabel.SetText("{:,}".format(int(count)).replace(",","."));button.Show();button.countLabel.Show()
        for view,controls in enumerate((self._leftControls,self._rightControls)):
            for control in controls:
                if self._narrow and view!=self._view:control.Hide()
                else:control.Show()
        self._enable()

    def SwitchView(self,view):
        if not self._busy and view in (0,1):self._view=view;self._draw()

    def SelectBag(self,row):
        if self._busy:return
        index=self._bagPage*self._rowsPerPage+row
        if index<len(self._bag):self._cell=self._bag[index][0];self._draw()

    def SelectLedger(self,row):
        if self._busy:return
        rows=self._visibleLedger();index=self._ledgerPage*self._rowsPerPage+row
        if index<len(rows):self._vnum=rows[index][0];self._draw()

    def BagPage(self,delta):
        if not self._busy:self._bagPage=max(0,min(max(0,(len(self._bag)-1)//self._rowsPerPage),self._bagPage+delta));self._cell=None;self._draw()

    def LedgerPage(self,delta):
        if not self._busy:self._ledgerPage=max(0,min(max(0,(len(self._visibleLedger())-1)//self._rowsPerPage),self._ledgerPage+delta));self._vnum=None;self._draw()

    def ApplySearch(self):
        if not self._busy:self._ledgerPage=0;self._vnum=None;self._draw()

    def Deposit(self):
        if self._cell is not None:self._send(1,cell=self._cell)

    def Withdraw(self):
        try:amount=int(self.amount.GetText())
        except (ValueError,TypeError):amount=0
        if not 1<=amount<=200:self._status("Çekilecek adet 1 ile 200 arasında olmalı.");return
        if self._vnum is not None:self._send(2,vnum=self._vnum,amount=amount)

    def Receive(self,sequence,action,status,balance,cursor,more,rows):
        if sequence!=self._sequence or action!=self._action or not self._busy:return
        self._busy=False
        if status:
            self._status(MESSAGES[status] if 0<=status<len(MESSAGES) else "İşlem doğrulanamadı.")
            self._refreshBag();return
        if action==0:
            for vnum,count in rows:self._catalog[vnum]=count
            if len(self._catalog)>512 or (more and (not rows or cursor<=self._cursor)):
                self._status("Depo verisi geçersiz; Yenile ile tekrar deneyin.");self._enable();return
            if more:
                self._cursor=cursor;self._send(0,cursor=cursor);return
            self._status("Arama tüm depoyu kapsar. Yatırma tam yığını, çekme seçilen adedi taşır.")
            self._draw()
        else:self.Refresh()

    def OnUpdate(self):
        if self._busy and app.GetTime()-self._sentAt>15:
            self._busy=False;self._action=-1
            self._status("Sonuç alınamadı; Yenile ile kaydı kontrol edin.")
            self._enable()

    def OnPressEscapeKey(self):
        self.Close();return True
