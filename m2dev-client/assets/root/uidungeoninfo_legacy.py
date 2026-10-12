# M2DEV — Modern Dungeon Info Tracker (Zindan Bilgi Takip Sistemi)
import ui
import net
import item
import chat
import app
import player

DUNGEON_METADATA = {
    1: {"name": "Seytan Kulesi", "boss": "Lusifer / Azrail (Lv 75)", "minLv": 40, "maxLv": 300, "type": "Solo / Grup", "ticket": 0, "tCount": 0, "cd": "Sure Yok", "desc": "9 katli seytan kulesi. Demirci ve Azrail ile efsanevi oduller."},
    2: {"name": "Seytan Katakombu", "boss": "Dr. House / Azrail (Lv 85)", "minLv": 75, "maxLv": 300, "type": "Solo / Grup", "ticket": 30319, "tCount": 1, "cd": "30 Dakika", "desc": "7 katli labirent yeralti mezarligi."},
    3: {"name": "Beran-Setaou", "boss": "Mavi Ejderha (Lv 97)", "minLv": 75, "maxLv": 300, "type": "Grup", "ticket": 30179, "tCount": 3, "cd": "60 Dakika", "desc": "Surgun Magarasi kristal odasinda ejderha savasi."},
    4: {"name": "Razador Kalesi", "boss": "Kirmizi Ejderha (Lv 105)", "minLv": 100, "maxLv": 300, "type": "Solo / Grup", "ticket": 71095, "tCount": 1, "cd": "60 Dakika", "desc": "Ates diyari alev kalesi. Guclu efsunlar ve donusumler."},
    5: {"name": "Nemere Kulesi", "boss": "Nemere (Lv 105)", "minLv": 100, "maxLv": 300, "type": "Solo / Grup", "ticket": 71095, "tCount": 1, "cd": "60 Dakika", "desc": "Sohan dagi buz gozetleme kulesi. Savasci ve Ninja gorevleri."},
    6: {"name": "Zodyak Tapinagi", "boss": "Zodyak Patronu (Lv 115)", "minLv": 105, "maxLv": 300, "type": "Solo / Grup", "ticket": 33026, "tCount": 2, "cd": "120 Dakika", "desc": "12 burc ve portal tapinagi. Zodyak silahlari."},
    7: {"name": "Meley Ini", "boss": "Meley Kralicesi (Lv 115)", "minLv": 105, "maxLv": 300, "type": "Grup", "ticket": 71095, "tCount": 2, "cd": "120 Dakika", "desc": "Ejderha siginagi lonca zindani."},
    8: {"name": "Hidra Savunmasi", "boss": "Buyuk Hidra (Lv 120)", "minLv": 110, "maxLv": 300, "type": "Solo / Grup", "ticket": 71095, "tCount": 2, "cd": "90 Dakika", "desc": "Gemi savunmasi ve dalga modu."},
    9: {"name": "Jotun Thrym", "boss": "Jotun Thrym (Lv 125)", "minLv": 115, "maxLv": 300, "type": "Solo / Grup", "ticket": 30613, "tCount": 1, "cd": "120 Dakika", "desc": "Buyulu orman derinlikleri. Efsanevi orman cevherleri."},
    10: {"name": "Kristal Zindan", "boss": "Gokyuzu Ejderhasi (Lv 135)", "minLv": 130, "maxLv": 300, "type": "Solo / Grup", "ticket": 71095, "tCount": 3, "cd": "120 Dakika", "desc": "Celestial World 2.0 ozel gokyuzu kristal zindani."},
}

class DungeonInfoWindow(ui.BoardWithTitleBar):
    def __init__(self):
        ui.BoardWithTitleBar.__init__(self)
        self.dungeonData = {}
        self.selectedDungeon = 1
        self.dungeonButtons = []
        self.lastTime = 0
        self.__BuildUI()

    def __del__(self):
        ui.BoardWithTitleBar.__del__(self)

    def __BuildUI(self):
        self.SetSize(660, 520)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Zindan Bilgi ve Takip Sistemi")
        self.SetCloseEvent(self.Close)

        # Left List Background
        self.listBg = ui.Bar()
        self.listBg.SetParent(self)
        self.listBg.SetPosition(12, 35)
        self.listBg.SetSize(250, 470)
        self.listBg.SetColor(0xC0101520)
        self.listBg.Show()

        # Left List Title
        self.listTitle = ui.TextLine()
        self.listTitle.SetParent(self.listBg)
        self.listTitle.SetPosition(10, 8)
        self.listTitle.SetText("Zindan Listesi")
        self.listTitle.Show()

        # Generate 10 Dungeon Buttons
        yPos = 30
        for dId in range(1, 11):
            btn = ui.Button()
            btn.SetParent(self.listBg)
            btn.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
            btn.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
            btn.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
            btn.SetPosition(12, yPos)
            m = DUNGEON_METADATA.get(dId, {"name": f"Zindan {dId}"})
            btn.SetText(m["name"])
            btn.SetEvent(lambda idx=dId: self.__SelectDungeon(idx))
            btn.Show()

            # Status Badge text right next to button
            badge = ui.TextLine()
            badge.SetParent(self.listBg)
            badge.SetPosition(145, yPos + 4)
            badge.SetText("HAZIR")
            badge.Show()

            self.dungeonButtons.append((btn, badge))
            yPos += 42

        # Right Detail Card
        self.cardBg = ui.Bar()
        self.cardBg.SetParent(self)
        self.cardBg.SetPosition(270, 35)
        self.cardBg.SetSize(376, 470)
        self.cardBg.SetColor(0xC0101520)
        self.cardBg.Show()

        # Header bar
        self.cardHeader = ui.Bar()
        self.cardHeader.SetParent(self.cardBg)
        self.cardHeader.SetPosition(8, 8)
        self.cardHeader.SetSize(360, 45)
        self.cardHeader.SetColor(0x801e293b)
        self.cardHeader.Show()

        self.titleLabel = ui.TextLine()
        self.titleLabel.SetParent(self.cardHeader)
        self.titleLabel.SetPosition(12, 12)
        self.titleLabel.SetText("Seytan Kulesi")
        self.titleLabel.Show()

        # Info Box
        self.infoBox = ui.Bar()
        self.infoBox.SetParent(self.cardBg)
        self.infoBox.SetPosition(8, 60)
        self.infoBox.SetSize(360, 190)
        self.infoBox.SetColor(0x801e293b)
        self.infoBox.Show()

        self.bossLabel = ui.TextLine()
        self.bossLabel.SetParent(self.infoBox)
        self.bossLabel.SetPosition(12, 10)
        self.bossLabel.SetText("Patron: Lusifer / Azrail")
        self.bossLabel.Show()

        self.levelLabel = ui.TextLine()
        self.levelLabel.SetParent(self.infoBox)
        self.levelLabel.SetPosition(12, 35)
        self.levelLabel.SetText("Gereken Seviye: 40 - 300")
        self.levelLabel.Show()

        self.typeLabel = ui.TextLine()
        self.typeLabel.SetParent(self.infoBox)
        self.typeLabel.SetPosition(12, 60)
        self.typeLabel.SetText("Giris Turu: Solo / Grup")
        self.typeLabel.Show()

        self.cdLabel = ui.TextLine()
        self.cdLabel.SetParent(self.infoBox)
        self.cdLabel.SetPosition(12, 85)
        self.cdLabel.SetText("Bekleme Suresi: Sure Yok")
        self.cdLabel.Show()

        self.statusLabel = ui.TextLine()
        self.statusLabel.SetParent(self.infoBox)
        self.statusLabel.SetPosition(12, 110)
        self.statusLabel.SetText("Durum: Girise Hazir")
        self.statusLabel.Show()

        self.descLabel = ui.TextLine()
        self.descLabel.SetParent(self.infoBox)
        self.descLabel.SetPosition(12, 140)
        self.descLabel.SetText("9 katli seytan kulesi.")
        self.descLabel.Show()

        # Ticket Box
        self.ticketBox = ui.Bar()
        self.ticketBox.SetParent(self.cardBg)
        self.ticketBox.SetPosition(8, 260)
        self.ticketBox.SetSize(360, 80)
        self.ticketBox.SetColor(0x801e293b)
        self.ticketBox.Show()

        self.ticketTitle = ui.TextLine()
        self.ticketTitle.SetParent(self.ticketBox)
        self.ticketTitle.SetPosition(12, 8)
        self.ticketTitle.SetText("Giris Bileti:")
        self.ticketTitle.Show()

        self.ticketSlot = ui.GridSlotWindow()
        self.ticketSlot.SetParent(self.ticketBox)
        self.ticketSlot.SetPosition(12, 30)
        self.ticketSlot.ArrangeSlot(0, 1, 1, 32, 32, 0, 0)
        self.ticketSlot.Show()

        self.ticketNameLabel = ui.TextLine()
        self.ticketNameLabel.SetParent(self.ticketBox)
        self.ticketNameLabel.SetPosition(55, 36)
        self.ticketNameLabel.SetText("Ucretsiz")
        self.ticketNameLabel.Show()

        # Teleport Button
        self.btnWarp = ui.Button()
        self.btnWarp.SetParent(self.cardBg)
        self.btnWarp.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnWarp.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnWarp.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnWarp.SetPosition(100, 370)
        self.btnWarp.SetText("Zindana Isinlan")
        self.btnWarp.SetEvent(self.__OnWarp)
        self.btnWarp.Show()

        self.hintText = ui.TextLine()
        self.hintText.SetParent(self.cardBg)
        self.hintText.SetPosition(20, 420)
        self.hintText.SetText("F9 tusuna basarak bu pencereyi acip kapatabilirsiniz.")
        self.hintText.Show()

    def __SelectDungeon(self, dId):
        self.selectedDungeon = dId
        self.__RefreshCard()

    def __OnWarp(self):
        net.SendChatPacket(f"/dungeon_info warp {self.selectedDungeon}")

    def __RefreshCard(self):
        m = DUNGEON_METADATA.get(self.selectedDungeon, None)
        if not m:
            return

        self.titleLabel.SetText(m["name"])
        self.bossLabel.SetText(f"Patron: {m['boss']}")
        self.levelLabel.SetText(f"Gereken Seviye: {m['minLv']} - {m['maxLv']}")
        self.typeLabel.SetText(f"Giris Turu: {m['type']}")
        self.descLabel.SetText(m["desc"])

        serverData = self.dungeonData.get(self.selectedDungeon, None)
        remainCd = serverData.get("remainCd", 0) if serverData else 0
        isAvailable = serverData.get("isAvail", 0) if serverData else 0

        if remainCd > 0:
            mMin, mSec = divmod(remainCd, 60)
            self.cdLabel.SetText(f"Kalan Bekleme: {mMin:02d}:{mSec:02d}")
            self.statusLabel.SetText("Durum: BEKLEMEDE")
            self.btnWarp.Disable()
        else:
            self.cdLabel.SetText(f"Bekleme Suresi: {m['cd']}")
            myLevel = player.GetStatus(player.LEVEL) if hasattr(player, "LEVEL") else 1
            if myLevel < m["minLv"] or myLevel > m["maxLv"]:
                self.statusLabel.SetText("Durum: Seviye Yetersiz!")
                self.btnWarp.Disable()
            elif isAvailable != 1:
                self.statusLabel.SetText("Durum: Giris kapisi kapali")
                self.btnWarp.Disable()
            else:
                self.statusLabel.SetText("Durum: GIRISE HAZIR")
                self.btnWarp.Enable()

        ticketVnum = m["ticket"]
        tCount = m["tCount"]
        if ticketVnum > 0:
            item.SelectItem(ticketVnum)
            tName = item.GetItemName()
            self.ticketSlot.SetItemSlot(0, ticketVnum, 0)
            self.ticketNameLabel.SetText(f"{tName} x{tCount}")
        else:
            self.ticketSlot.ClearSlot(0)
            self.ticketNameLabel.SetText("Giris Ucretsiz")

    def UpdateDungeon(self, dIndex, minLv, maxLv, partyType, ticketVnum, ticketCount, remainCd, bossVnum, isAvail):
        self.dungeonData[dIndex] = {
            "minLv": minLv,
            "maxLv": maxLv,
            "partyType": partyType,
            "ticketVnum": ticketVnum,
            "ticketCount": ticketCount,
            "remainCd": remainCd,
            "bossVnum": bossVnum,
            "isAvail": isAvail,
        }

        # Update left badge
        if 1 <= dIndex <= len(self.dungeonButtons):
            btn, badge = self.dungeonButtons[dIndex - 1]
            if remainCd > 0:
                mMin, mSec = divmod(remainCd, 60)
                badge.SetText(f"{mMin:02d}:{mSec:02d}")
            elif isAvail == 0:
                badge.SetText("KAPALI")
            else:
                badge.SetText("HAZIR")

        if dIndex == self.selectedDungeon:
            self.__RefreshCard()

    def OnUpdate(self):
        now = app.GetTime()
        if now - self.lastTime >= 1.0:
            self.lastTime = now
            for dId, dInfo in self.dungeonData.items():
                if dInfo.get("remainCd", 0) > 0:
                    dInfo["remainCd"] = max(0, dInfo["remainCd"] - 1)
                    if 1 <= dId <= len(self.dungeonButtons):
                        btn, badge = self.dungeonButtons[dId - 1]
                        if dInfo["remainCd"] > 0:
                            mMin, mSec = divmod(dInfo["remainCd"], 60)
                            badge.SetText(f"{mMin:02d}:{mSec:02d}")
                        else:
                            badge.SetText("YENILE")
            if self.selectedDungeon in self.dungeonData:
                self.__RefreshCard()

    def Open(self):
        net.SendChatPacket("/dungeon_info list")
        self.Show()
        self.SetTop()
        self.__RefreshCard()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True
