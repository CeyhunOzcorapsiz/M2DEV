"""Posta Kutusu: delivered items keep their ID, sockets and bonuses until one atomic claim."""
import app
import ui
import item
import net
import uimodern
import uitooltip
import wndMgr

MESSAGES=("Teslim alındı.","Başka bir aktarım sürüyor; kısa süre sonra tekrar deneyin.",
          "Posta listesi değişmiş olabilir; Yenile ile tekrar deneyin.",
          "Bu eşya şu an teslim alınamıyor.","Çantada eşyanın kapladığı alana uygun yer yok.",
          "Bu posta artık bulunmuyor; başka bir karakterle teslim alınmış olabilir.",
          "Posta bilgisi okunamadı; Yenile ile tekrar deneyin.",
          "İşlem doğrulanamadı; yeniden girişte kayıtlar kontrol edilecek.")
KINDS={1:"Sistem",2:"Dolu çanta",3:"Pazar iadesi",4:"GM",5:"Savaş Bileti"}
MAX_ROWS=5000

def Name(vnum):
    item.SelectItem(vnum)
    return item.GetItemName() or str(vnum)

def Age(created):
    if not created:return ""
    days=max(0,int(app.GetGlobalTimeStamp())-int(created))//86400
    return "bugün" if days==0 else "{} gün önce".format(days)

class MailboxWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width=max(300,min(460,wndMgr.GetScreenWidth()-20))
        self._height=max(260,min(420,wndMgr.GetScreenHeight()-20))
        self._rowsPerPage=max(1,min(8,(self._height-190)//28))
        self.SetSize(self._width,self._height)
        self.SetTitleName("Posta Kutusu")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0,(wndMgr.GetScreenWidth()-self._width)//2),max(0,(wndMgr.GetScreenHeight()-self._height)//2))
        self._sequence=0
        self._busy=False
        self._action=-1
        self._cursor=0
        self._mails={}
        self._page=0
        self._selected=None
        self._children=[]
        self._buttons=[]
        self._rows=[]
        self._text(15,32,"Ödüller ve dolu çantadan gelen eşyalar burada bekler.")
        self.search=ui.EditLine()
        self.search.SetParent(self)
        self.search.SetPosition(15,58)
        self.search.SetSize(self._width-120,20)
        self.search.SetMax(60)
        self.search.SetText("")
        self.search.SetReturnEvent(ui.__mem_func__(self.ApplySearch))
        self.search.Show()
        self._button(self._width-94,56,"Ara",self.ApplySearch,"compact")
        for index in range(self._rowsPerPage):
            button=self._button(15,86+index*28,"",lambda row=index:self.Select(row),"large")
            detail=self._text(140,89+index*28,"")
            button.detailLabel=detail
            self._rows.append(button)
        paging=90+self._rowsPerPage*28
        self._button(15,paging,"Önceki",lambda:self.Page(-1),"middle")
        self._button(122,paging,"Sonraki",lambda:self.Page(1),"middle")
        actionY=paging+34
        self.claim=self._button(15,actionY,"Teslim al",self.Claim,"large",role="primary")
        self._button(self._width-94,actionY,"Yenile",self.Refresh,"compact")
        self.status=self._text(15,actionY+38,"Teslim alınana kadar eşyanın bonus ve taşları korunur.")
        self.tooltip=uitooltip.ItemToolTip()
        self.tooltip.HideToolTip()
        self.Hide()

    def _text(self,x,y,caption):
        label=ui.TextLine();label.SetParent(self);label.SetPosition(x,y);label.SetText(caption)
        label.AddFlag("not_pick");label.Show();self._children.append(label);return label

    def _button(self,x,y,caption,event,size,role="secondary"):
        button=uimodern.CreateButton(role=role,size=size);button.SetParent(self);button.SetPosition(x,y)
        button.SetText(caption);button.SetEvent(event);button.Show();self._buttons.append(button);return button

    def _status(self,text):
        uimodern.SetBoundedLabel(self.status,text,self._width-30)

    def _enable(self):
        for button in self._buttons:
            if self._busy:button.Disable()
            else:button.Enable()
        if self._selected is None:self.claim.Disable()

    def _send(self,action,mail=0,cursor=0):
        if self._busy or self._sequence>=0xFFFFFFFF:return False
        self._sequence+=1;self._action=action;self._busy=True
        if not hasattr(net,"SendMailbox") or not net.SendMailbox(action,self._sequence,mail,cursor):
            self._busy=False;self._status("Oyun bağlantısı hazır değil.");self._enable();return False
        self._status("Posta kaydı doğrulanıyor…");self._enable();return True

    def _visible(self):
        search=self.search.GetText().strip().casefold()
        rows=[row for row in self._mails.values() if not search or search in Name(row[1]).casefold() or search in str(row[1])]
        return sorted(rows,key=lambda row:row[0])

    def _draw(self):
        rows=self._visible()
        self._page=min(self._page,max(0,(len(rows)-1)//self._rowsPerPage))
        for index,button in enumerate(self._rows):
            offset=self._page*self._rowsPerPage+index
            if offset>=len(rows):
                button.Hide();button.detailLabel.Hide();continue
            row=rows[offset];caption=Name(row[1])
            if row[2]>1:caption="{} x{}".format(caption,row[2])
            button.SetText(uimodern.FitText(caption,106));button.SetToolTipText(caption)
            if hasattr(button,"SetSelected"):button.SetSelected(row[0]==self._selected)
            button.detailLabel.SetText("{} · {}".format(KINDS.get(row[4],"Posta"),Age(row[5])))
            button.Show();button.detailLabel.Show()
        self._enable()

    def Open(self):
        self.Show();self.SetTop()
        if not self._busy:self.Refresh()

    def Close(self):
        # A submitted claim is resolved by game/db, never by closing the window.
        if self.tooltip:self.tooltip.HideToolTip()
        self.Hide()

    def Destroy(self):
        self.Close();self.tooltip=None;self._children=[];self._buttons=[];self._rows=[]

    def Refresh(self):
        if self._busy:return
        self._mails={};self._cursor=0;self._page=0;self._selected=None
        self._draw();self._send(0)

    def ApplySearch(self):
        self._page=0;self._draw()

    def Page(self,delta):
        self._page=max(0,self._page+delta);self._draw()

    def Select(self,index):
        if self._busy:return
        rows=self._visible();offset=self._page*self._rowsPerPage+index
        if offset>=len(rows):return
        row=rows[offset];self._selected=row[0];self._draw()
        self.tooltip.ClearToolTip();self.tooltip.AddItemData(row[1],list(row[6]),list(row[7]));self.tooltip.ShowToolTip()

    def Claim(self):
        if self._selected is not None:self._send(1,mail=self._selected)

    def Receive(self,sequence,action,status,cursor,more,rows):
        if sequence!=self._sequence or action!=self._action or not self._busy:return
        self._busy=False
        if status:
            self._status(MESSAGES[status] if 0<=status<len(MESSAGES) else "İşlem doğrulanamadı.")
            if action==1 and status==5:self._mails.pop(self._selected,None);self._selected=None
            self._draw();return
        if action==0:
            for row in rows:self._mails[row[0]]=row
            if len(self._mails)>MAX_ROWS or (more and (not rows or cursor<=self._cursor)):
                self._status("Posta verisi geçersiz; Yenile ile tekrar deneyin.");self._enable();return
            if more:self._cursor=cursor;self._send(0,cursor=cursor);return
            self._status("{} posta bekliyor.".format(len(self._mails)) if self._mails else "Posta kutun boş.")
            self._draw()
        else:
            self._mails.pop(self._selected,None);self._selected=None
            if self.tooltip:self.tooltip.HideToolTip()
            self._status(MESSAGES[0]);self._draw()
