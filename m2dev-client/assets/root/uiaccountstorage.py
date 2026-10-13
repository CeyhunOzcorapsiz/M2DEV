"""Typed account vault; full-stack transfers, original identity and properties."""
import app
import item
import player
import net
import uimodern
import uimaterialstorage
import uitooltip

MESSAGES=("Tamamlandı","Başka bir aktarım sürüyor; kısa süre sonra tekrar deneyin.",
          "Eşya listesi değişmiş olabilir; Yenile ile tekrar deneyin.",
          "Bu eşya aktarılamıyor; bağlı, süreli veya özel sistem eşyası olabilir.",
          "Çantada veya hesap deposunda eşyanın kapladığı alana uygun yer yok.",
          "Eşya artık depoda bulunmuyor.","Depo bilgisi okunamadı; Yenile ile tekrar deneyin.",
          "İşlem doğrulanamadı; yeniden girişte kayıtlar kontrol edilecek.")

class AccountWindow(uimaterialstorage.MaterialWindow):
    def __init__(self):
        super().__init__()
        self.SetTitleName("Hesap Deposu")
        self._children[0].SetText("Karakterler arasında güvenli eşya aktarımı")
        self.deposit.SetText("Eşyayı yatır")
        self.withdraw.SetText("Eşyayı çek")
        self.amount.Hide()
        self._rightControls.remove(self.amount)
        self.tooltip=uitooltip.ItemToolTip()

    def _send(self,action,cell=0,vnum=0,amount=0,cursor=0):
        if self._busy or self._sequence>=0xFFFFFFFF:return False
        self._sequence+=1;self._action=action;self._busy=True;self._sentAt=app.GetTime()
        if not hasattr(net,"SendAccountStorage") or not net.SendAccountStorage(action,self._sequence,cell,vnum,cursor):
            self._busy=False;self._status("Oyun bağlantısı hazır değil.");self._enable();return False
        self._status("Eşya kaydı doğrulanıyor…");self._enable();return True

    def _refreshBag(self):
        self._bag=[]
        for cell in range(player.INVENTORY_PAGE_SIZE*player.INVENTORY_PAGE_COUNT):
            vnum=player.GetItemIndex(cell)
            if not vnum:continue
            item.SelectItem(vnum)
            if item.GetItemType() in (1,2,3,4,5,10,12,13,14,17,20,21,22,23,24,34):self._bag.append((cell,vnum,player.GetItemCount(cell)))
        self._cell=None;self._bagPage=min(self._bagPage,max(0,(len(self._bag)-1)//self._rowsPerPage));self._draw()

    def _visibleLedger(self):
        search=self.search.GetText().strip().casefold()
        return sorted([row for row in self._catalog.values() if not search or search in uimaterialstorage.Name(row[1]).casefold() or search in str(row[1])],key=lambda row:(uimaterialstorage.Name(row[1]).casefold(),row[0]))

    def _draw(self):
        ledger=self._visibleLedger();self._ledgerPage=min(self._ledgerPage,max(0,(len(ledger)-1)//self._rowsPerPage))
        for buttons,rows,page in ((self._left,self._bag,self._bagPage),(self._right,ledger,self._ledgerPage)):
            for index,button in enumerate(buttons):
                offset=page*self._rowsPerPage+index
                if offset>=len(rows) or (self._narrow and self._view!=(0 if buttons is self._left else 1)):button.Hide();button.countLabel.Hide();continue
                row=rows[offset];caption=uimaterialstorage.Name(row[1]);button.SetText(uimodern.FitText(caption,106));button.SetToolTipText(caption)
                if hasattr(button,"SetSelected"):button.SetSelected(row[0]==(self._cell if buttons is self._left else self._vnum))
                button.countLabel.SetText("{:,}".format(int(row[2])).replace(",","."));button.Show();button.countLabel.Show()
        for view,controls in enumerate((self._leftControls,self._rightControls)):
            for control in controls:
                if self._narrow and view!=self._view:control.Hide()
                else:control.Show()
        self._enable()

    def SelectLedger(self,index):
        if self._busy:return
        rows=self._visibleLedger();offset=self._ledgerPage*self._rowsPerPage+index
        if offset<len(rows):
            row=rows[offset];self._vnum=row[0];self._draw()
            self.tooltip.ClearToolTip();self.tooltip.AddItemData(row[1],list(row[5]),list(row[6]));self.tooltip.ShowToolTip()

    def Withdraw(self):
        if self._vnum is not None:self._send(2,vnum=self._vnum)

    def Receive(self,sequence,action,status,cursor,more,rows):
        if sequence!=self._sequence or action!=self._action or not self._busy:return
        self._busy=False
        if status:
            self._status(MESSAGES[status] if 0<=status<len(MESSAGES) else "İşlem doğrulanamadı.");self._refreshBag();return
        if action==0:
            for row in rows:self._catalog[row[0]]=row
            if len(self._catalog)>180 or (more and (not rows or cursor<=self._cursor)):
                self._status("Depo verisi geçersiz; Yenile ile tekrar deneyin.");self._enable();return
            if more:self._cursor=cursor;self._send(0,cursor=cursor);return
            self._status("Tüm eşyalar aranabilir. Bonus ve soketler korunur; aktarım tam yığını taşır.");self._draw()
        else:self.Refresh()

    def Close(self):
        if getattr(self,"tooltip",None):self.tooltip.HideToolTip()
        super().Close()

    def Destroy(self):
        super().Destroy();self.tooltip=None
