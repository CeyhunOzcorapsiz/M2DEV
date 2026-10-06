# M2DEV — Modern Remote Biologist Window (Uzaktan Biyolog Sistemi)
import ui
import net
import item
import chat
import app

BIOLOGIST_MISSIONS = {
    1: {"name": "Ork Disi Arastirmasi", "level": 30, "item": 30006, "soul": 30220, "count": 10, "reward": "+10 Hareket Hizi (Kalıcı)"},
    2: {"name": "Lanet Kitabi Arastirmasi", "level": 40, "item": 30047, "soul": 30221, "count": 15, "reward": "+5 Saldiri Hizi (Kalıcı)"},
    3: {"name": "Seytan Hatirasi Arastirmasi", "level": 50, "item": 30015, "soul": 30222, "count": 15, "reward": "+60 Savunma (Kalıcı)"},
    4: {"name": "Buz Topu Arastirmasi", "level": 60, "item": 30050, "soul": 30223, "count": 20, "reward": "+50 Saldiri Degeri (Kalıcı)"},
    5: {"name": "Zelkova Dali Arastirmasi", "level": 70, "item": 30165, "soul": 30224, "count": 25, "reward": "+11% Hareket Hizi, +10% Hasar Azaltma"},
    6: {"name": "Tugyis Tabelasi Arastirmasi", "level": 80, "item": 30166, "soul": 30225, "count": 30, "reward": "+6% Saldiri Hizi, +10% Hasar Artisi"},
    7: {"name": "Kirmizi Dal Arastirmasi", "level": 85, "item": 30167, "soul": 30226, "count": 40, "reward": "+10% Karakter Savunmasi (Kalıcı)"},
    8: {"name": "Liderin Notlari Arastirmasi", "level": 90, "item": 30168, "soul": 30227, "count": 50, "reward": "+10% Yari Insanlara Karsi Guclu"},
    9: {"name": "Kemik Ozutu (Seon-Pyeong)", "level": 92, "item": 30251, "soul": 30228, "count": 10, "reward": "Secmeli: +1000 HP / +120 Savunma / +51 Saldiri", "choices": ["+1000 Max HP", "+120 Savunma", "+51 Saldiri Degeri"]},
    10: {"name": "Beran-Setaou Tasi (Seon-Pyeong)", "level": 94, "item": 30252, "soul": 30229, "count": 10, "reward": "Secmeli: +1100 HP / +140 Savunma / +60 Saldiri", "choices": ["+1100 Max HP", "+140 Savunma", "+60 Saldiri Degeri"]},
    11: {"name": "Kemik Mucevheri Arastirmasi", "level": 105, "item": 30253, "soul": 30230, "count": 10, "reward": "+10% Canavarlara Karsi Guclu"},
    12: {"name": "Ejderha Kristali Arastirmasi", "level": 120, "item": 30254, "soul": 30231, "count": 15, "reward": "+10% Metin & Patron Hasari"},
}

class BiologistWindow(ui.BoardWithTitleBar):
    def __init__(self):
        ui.BoardWithTitleBar.__init__(self)
        self.missionId = 1
        self.curCount = 0
        self.maxCount = 10
        self.remainSec = 0
        self.itemVnum = 30006
        self.soulStoneVnum = 30220
        self.hasElixir = 0
        self.inSoulStonePhase = 0
        self.needChoice = 0
        self.reqLevel = 30
        self.selectedChoice = 1
        self.lastTime = 0
        self.choiceButtons = []
        self.__BuildUI()

    def __del__(self):
        ui.BoardWithTitleBar.__del__(self)

    def __BuildUI(self):
        self.SetSize(420, 480)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Uzaktan Biyolog Arastirmasi")
        self.SetCloseEvent(self.Close)

        # Main background box
        self.mainBox = ui.Bar()
        self.mainBox.SetParent(self)
        self.mainBox.SetPosition(12, 35)
        self.mainBox.SetSize(396, 432)
        self.mainBox.SetColor(0xC0101520)
        self.mainBox.Show()

        # Mission Header Box
        self.headerBox = ui.Bar()
        self.headerBox.SetParent(self.mainBox)
        self.headerBox.SetPosition(8, 8)
        self.headerBox.SetSize(380, 50)
        self.headerBox.SetColor(0x801e293b)
        self.headerBox.Show()

        self.titleText = ui.TextLine()
        self.titleText.SetParent(self.headerBox)
        self.titleText.SetPosition(12, 8)
        self.titleText.SetText("Gorev: Ork Disi Arastirmasi")
        self.titleText.Show()

        self.levelText = ui.TextLine()
        self.levelText.SetParent(self.headerBox)
        self.levelText.SetPosition(12, 28)
        self.levelText.SetText("Gereken Seviye: 30")
        self.levelText.Show()

        # Item info box
        self.itemBox = ui.Bar()
        self.itemBox.SetParent(self.mainBox)
        self.itemBox.SetPosition(8, 64)
        self.itemBox.SetSize(380, 75)
        self.itemBox.SetColor(0x801e293b)
        self.itemBox.Show()

        self.itemSlot = ui.GridSlotWindow()
        self.itemSlot.SetParent(self.itemBox)
        self.itemSlot.SetPosition(12, 8)
        self.itemSlot.ArrangeSlot(0, 1, 1, 32, 32, 0, 0)
        self.itemSlot.Show()

        self.itemText = ui.TextLine()
        self.itemText.SetParent(self.itemBox)
        self.itemText.SetPosition(55, 12)
        self.itemText.SetText("Gereken: Ork Disi")
        self.itemText.Show()

        self.countText = ui.TextLine()
        self.countText.SetParent(self.itemBox)
        self.countText.SetPosition(55, 34)
        self.countText.SetText("Teslim Edilen: 0 / 10")
        self.countText.Show()

        # Progress bar background
        self.progressBg = ui.Bar()
        self.progressBg.SetParent(self.itemBox)
        self.progressBg.SetPosition(12, 54)
        self.progressBg.SetSize(356, 12)
        self.progressBg.SetColor(0xFF222222)
        self.progressBg.Show()

        self.progressBar = ui.Bar()
        self.progressBar.SetParent(self.progressBg)
        self.progressBar.SetPosition(0, 0)
        self.progressBar.SetSize(0, 12)
        self.progressBar.SetColor(0xFF38bdf8)
        self.progressBar.Show()

        # Status & Cooldown Box
        self.statusBox = ui.Bar()
        self.statusBox.SetParent(self.mainBox)
        self.statusBox.SetPosition(8, 145)
        self.statusBox.SetSize(380, 60)
        self.statusBox.SetColor(0x801e293b)
        self.statusBox.Show()

        self.timerLabel = ui.TextLine()
        self.timerLabel.SetParent(self.statusBox)
        self.timerLabel.SetPosition(12, 10)
        self.timerLabel.SetText("Durum: Teslim Edilebilir")
        self.timerLabel.Show()

        self.chanceLabel = ui.TextLine()
        self.chanceLabel.SetParent(self.statusBox)
        self.chanceLabel.SetPosition(12, 32)
        self.chanceLabel.SetText("Basari Sansi: %60")
        self.chanceLabel.Show()

        # Permanent Reward Box
        self.rewardBox = ui.Bar()
        self.rewardBox.SetParent(self.mainBox)
        self.rewardBox.SetPosition(8, 211)
        self.rewardBox.SetSize(380, 80)
        self.rewardBox.SetColor(0x801e293b)
        self.rewardBox.Show()

        self.rewardTitle = ui.TextLine()
        self.rewardTitle.SetParent(self.rewardBox)
        self.rewardTitle.SetPosition(12, 8)
        self.rewardTitle.SetText("Gorev Tamamlanma Odulu:")
        self.rewardTitle.Show()

        self.rewardDesc = ui.TextLine()
        self.rewardDesc.SetParent(self.rewardBox)
        self.rewardDesc.SetPosition(12, 28)
        self.rewardDesc.SetText("+10 Hareket Hizi (Kalıcı)")
        self.rewardDesc.Show()

        # Choice Radio Buttons for Lv 92/94
        self.choiceBox = ui.Bar()
        self.choiceBox.SetParent(self.rewardBox)
        self.choiceBox.SetPosition(8, 48)
        self.choiceBox.SetSize(364, 26)
        self.choiceBox.SetColor(0x00000000)
        self.choiceBox.Hide()

        for i in range(3):
            btn = ui.Button()
            btn.SetParent(self.choiceBox)
            btn.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
            btn.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
            btn.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
            btn.SetPosition(i * 122, 0)
            btn.SetText(f"Secim {i+1}")
            btn.SetEvent(lambda idx=i+1: self.__SelectChoice(idx))
            btn.Show()
            self.choiceButtons.append(btn)

        # Action Buttons
        self.btnDeliver = ui.Button()
        self.btnDeliver.SetParent(self.mainBox)
        self.btnDeliver.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnDeliver.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnDeliver.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnDeliver.SetPosition(18, 305)
        self.btnDeliver.SetText("Numune Teslim Et")
        self.btnDeliver.SetEvent(self.__OnDeliverItem)
        self.btnDeliver.Show()

        self.btnSoulStone = ui.Button()
        self.btnSoulStone.SetParent(self.mainBox)
        self.btnSoulStone.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnSoulStone.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnSoulStone.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnSoulStone.SetPosition(210, 305)
        self.btnSoulStone.SetText("Ruh Tasi Teslim Et")
        self.btnSoulStone.SetEvent(self.__OnDeliverSoulStone)
        self.btnSoulStone.Show()

        self.btnElixir = ui.Button()
        self.btnElixir.SetParent(self.mainBox)
        self.btnElixir.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnElixir.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnElixir.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnElixir.SetPosition(18, 345)
        self.btnElixir.SetText("Arastirmaci Ozutu (%90)")
        self.btnElixir.SetEvent(self.__OnUseElixir)
        self.btnElixir.Show()

        self.btnReset = ui.Button()
        self.btnReset.SetParent(self.mainBox)
        self.btnReset.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnReset.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnReset.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnReset.SetPosition(210, 345)
        self.btnReset.SetText("Sure Sifirla (Iksir)")
        self.btnReset.SetEvent(self.__OnResetCooldown)
        self.btnReset.Show()

        self.helpText = ui.TextLine()
        self.helpText.SetParent(self.mainBox)
        self.helpText.SetPosition(20, 395)
        self.helpText.SetText("Ipucu: Envanterden esyalar otomatik eksiltilir. F8 ile acip kapatabilirsiniz.")
        self.helpText.Show()

    def __SelectChoice(self, choiceIdx):
        self.selectedChoice = choiceIdx
        net.SendChatPacket(f"/biologist select {choiceIdx}")
        for i, btn in enumerate(self.choiceButtons):
            if i + 1 == choiceIdx:
                btn.Down()
            else:
                btn.SetUp()

    def __OnDeliverItem(self):
        net.SendChatPacket("/biologist deliver")

    def __OnDeliverSoulStone(self):
        net.SendChatPacket("/biologist soulstone")

    def __OnUseElixir(self):
        net.SendChatPacket("/biologist elixir")

    def __OnResetCooldown(self):
        net.SendChatPacket("/biologist reset")

    def UpdateData(self, missionId, curCount, maxCount, remainSec, itemVnum, soulStoneVnum, hasElixir, inSoulStonePhase, needChoice, reqLevel):
        self.missionId = missionId
        self.curCount = curCount
        self.maxCount = maxCount
        self.remainSec = remainSec
        self.itemVnum = itemVnum
        self.soulStoneVnum = soulStoneVnum
        self.hasElixir = hasElixir
        self.inSoulStonePhase = inSoulStonePhase
        self.needChoice = needChoice
        self.reqLevel = reqLevel
        self.lastTime = app.GetTime()

        if missionId == 999 or missionId > 12:
            self.titleText.SetText("Tum Biyolog Gorevleri Tamamlandi!")
            self.levelText.SetText("Tebrikler! Tum arastirmalar ve kalici bonuslar aktif.")
            self.itemText.SetText("Gorev Tamam")
            self.countText.SetText("100%")
            self.progressBar.SetSize(356, 12)
            self.progressBar.SetColor(0xFF22c55e)
            self.timerLabel.SetText("Durum: Tamamlandi")
            self.rewardDesc.SetText("Tum biyolog ozellikleri karakterinize kalici olarak islendi.")
            self.btnDeliver.Disable()
            self.btnSoulStone.Disable()
            self.btnElixir.Disable()
            self.btnReset.Disable()
            return

        mInfo = BIOLOGIST_MISSIONS.get(missionId, None)
        if mInfo:
            self.titleText.SetText(f"Gorev: {mInfo['name']}")
            self.levelText.SetText(f"Gereken Seviye: {mInfo['level']}")
            self.rewardDesc.SetText(mInfo['reward'])
            if "choices" in mInfo and (inSoulStonePhase or curCount >= maxCount):
                self.choiceBox.Show()
                for i, cText in enumerate(mInfo["choices"]):
                    if i < len(self.choiceButtons):
                        self.choiceButtons[i].SetText(cText)
            else:
                self.choiceBox.Hide()

        item.SelectItem(itemVnum)
        itemName = item.GetItemName()
        self.itemText.SetText(f"Gereken: {itemName}")
        self.itemSlot.SetItemSlot(0, itemVnum, 0)

        self.countText.SetText(f"Teslim Edilen: {curCount} / {maxCount}")
        if maxCount > 0:
            pct = min(1.0, float(curCount) / float(maxCount))
            self.progressBar.SetSize(int(356 * pct), 12)
        else:
            self.progressBar.SetSize(0, 12)

        if hasElixir:
            self.chanceLabel.SetText("Basari Sansi: %90 (Arastirmaci Ozutu Aktif)")
        else:
            self.chanceLabel.SetText("Basari Sansi: %60 (Normal)")

        if inSoulStonePhase:
            self.timerLabel.SetText("Durum: Ruh Tasi Bekleniyor!")
            self.btnDeliver.Disable()
            self.btnSoulStone.Enable()
        elif remainSec > 0:
            m, s = divmod(remainSec, 60)
            self.timerLabel.SetText(f"Durum: Bekleme Suresi ({m:02d}:{s:02d} kaldi)")
            self.btnDeliver.Disable()
            self.btnSoulStone.Disable()
        else:
            self.timerLabel.SetText("Durum: Teslim Edilebilir")
            self.btnDeliver.Enable()
            self.btnSoulStone.Disable()

    def OnUpdate(self):
        if self.remainSec > 0:
            now = app.GetTime()
            diff = int(now - self.lastTime)
            if diff >= 1:
                self.remainSec = max(0, self.remainSec - diff)
                self.lastTime = now
                if self.remainSec > 0:
                    m, s = divmod(self.remainSec, 60)
                    self.timerLabel.SetText(f"Durum: Bekleme Suresi ({m:02d}:{s:02d} kaldi)")
                else:
                    self.timerLabel.SetText("Durum: Teslim Edilebilir")
                    if not self.inSoulStonePhase:
                        self.btnDeliver.Enable()

    def Open(self):
        net.SendChatPacket("/biologist info")
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True
