# M2DEV — Modern Seasonal Battle Pass Window (Savas Bileti Sistemi)
import ui
import uimodern as uimodern
import net
import item
import chat
import app

BP_TIER_DATA = [
    {"tier": 1,  "reqExp": 1750,  "free": (71084, 200), "prem": (71052, 10)},
    {"tier": 2,  "reqExp": 3500,  "free": (70024, 25),  "prem": (71085, 50)},
    {"tier": 3,  "reqExp": 5250,  "free": (50513, 10),  "prem": (25041, 5)},
    {"tier": 4,  "reqExp": 7000,  "free": (71027, 20),  "prem": (71028, 20)},
    {"tier": 5,  "reqExp": 8750,  "free": (71095, 5),   "prem": (70005, 3)},
    {"tier": 6,  "reqExp": 10500, "free": (71084, 300), "prem": (71035, 5)},
    {"tier": 7,  "reqExp": 12250, "free": (71001, 1),   "prem": (25041, 10)},
    {"tier": 8,  "reqExp": 14000, "free": (50513, 15),  "prem": (71036, 5)},
    {"tier": 9,  "reqExp": 15750, "free": (71029, 20),  "prem": (71030, 20)},
    {"tier": 10, "reqExp": 17500, "free": (72054, 1),   "prem": (71095, 15)},
    {"tier": 11, "reqExp": 19250, "free": (71084, 400), "prem": (25041, 15)},
    {"tier": 12, "reqExp": 21000, "free": (70024, 50),  "prem": (71052, 25)},
    {"tier": 13, "reqExp": 22750, "free": (50513, 20),  "prem": (71035, 10)},
    {"tier": 14, "reqExp": 24500, "free": (71027, 50),  "prem": (70005, 5)},
    {"tier": 15, "reqExp": 26250, "free": (71095, 10),  "prem": (25041, 20)},
    {"tier": 16, "reqExp": 28000, "free": (71084, 500), "prem": (71085, 100)},
    {"tier": 17, "reqExp": 29750, "free": (70024, 100), "prem": (71036, 10)},
    {"tier": 18, "reqExp": 31500, "free": (50513, 30),  "prem": (25041, 25)},
    {"tier": 19, "reqExp": 33250, "free": (71095, 20),  "prem": (71052, 50)},
    {"tier": 20, "reqExp": 35000, "free": (71135, 100), "prem": (71144, 1)},
]

BP_MISSION_DATA = {
    1: "Canavar Avcisi",
    2: "Metin Tasi Yok Edici",
    3: "Patron Avcisi",
    4: "Zindan Fatihi",
    5: "Efsun Ustasi",
    6: "Demirci Ustasi",
    7: "Arastirmaci",
}

BattlePassBoard = uimodern.SystemBoardClass()

class BattlePassWindow(BattlePassBoard):
    def __init__(self):
        BattlePassBoard.__init__(self)
        self.curTier = 0
        self.curExp = 0
        self.isPremium = 0
        self.maskFree = 0
        self.maskPrem = 0
        self.missions = {}
        self.activeTab = 0 # 0: Missions, 1: Rewards
        self.tierPage = 0 # 0: Tiers 1-10, 1: Tiers 11-20
        self.missionCards = []
        self.rewardRows = []
        self.__BuildUI()

    def __del__(self):
        BattlePassBoard.__del__(self)

    def __BuildUI(self):
        self.SetSize(720, 540)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Sezonluk Savas Bileti (Battle Pass)")
        self.SetCloseEvent(self.Close)

        # Main background container
        self.mainBox = ui.Bar()
        self.mainBox.SetParent(self)
        self.mainBox.SetPosition(12, 35)
        self.mainBox.SetSize(696, 492)
        self.mainBox.SetColor(uimodern.PanelColor("panel", 0xC0101520))
        self.mainBox.Show()

        # Header Box
        self.headerBox = ui.Bar()
        self.headerBox.SetParent(self.mainBox)
        self.headerBox.SetPosition(8, 8)
        self.headerBox.SetSize(680, 55)
        self.headerBox.SetColor(uimodern.PanelColor("panel", 0x801e293b))
        self.headerBox.Show()

        self.titleLabel = ui.TextLine()
        self.titleLabel.SetParent(self.headerBox)
        self.titleLabel.SetPosition(12, 8)
        self.titleLabel.SetText("Sezon 1: Goklerin Uyanisi")
        self.titleLabel.Show()

        self.premBadge = ui.TextLine()
        self.premBadge.SetParent(self.headerBox)
        self.premBadge.SetPosition(250, 8)
        self.premBadge.SetText("[STANDART SURUM]")
        self.premBadge.Show()

        self.tierLabel = ui.TextLine()
        self.tierLabel.SetParent(self.headerBox)
        self.tierLabel.SetPosition(12, 30)
        self.tierLabel.SetText("Kademeler: Seviye 0 / 20")
        self.tierLabel.Show()

        # Exp Bar
        self.expBarBg = ui.Bar()
        self.expBarBg.SetParent(self.headerBox)
        self.expBarBg.SetPosition(250, 30)
        self.expBarBg.SetSize(415, 14)
        self.expBarBg.SetColor(0xFF222222)
        self.expBarBg.Show()

        self.expBar = ui.Bar()
        self.expBar.SetParent(self.expBarBg)
        self.expBar.SetPosition(0, 0)
        self.expBar.SetSize(0, 14)
        self.expBar.SetColor(0xFFf59e0b)
        self.expBar.Show()

        self.expText = ui.TextLine()
        self.expText.SetParent(self.expBarBg)
        self.expText.SetPosition(140, -1)
        self.expText.SetText("0 / 35000 EXP")
        self.expText.Show()

        # Navigation Tabs
        self.btnTabMissions = ui.Button()
        self.btnTabMissions.SetParent(self.mainBox)
        self.btnTabMissions.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_01.sub"))
        self.btnTabMissions.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_02.sub"))
        self.btnTabMissions.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnTabMissions, "d:/ymir work/ui/public/middle_button_03.sub")
        self.btnTabMissions.SetPosition(12, 68)
        self.btnTabMissions.SetText("Gorevler")
        self.btnTabMissions.SetEvent(lambda: self.__SwitchTab(0))
        self.btnTabMissions.Show()

        self.btnTabRewards = ui.Button()
        self.btnTabRewards.SetParent(self.mainBox)
        self.btnTabRewards.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_01.sub"))
        self.btnTabRewards.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_02.sub"))
        self.btnTabRewards.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnTabRewards, "d:/ymir work/ui/public/middle_button_03.sub")
        self.btnTabRewards.SetPosition(135, 68)
        self.btnTabRewards.SetText("Odul Seridi")
        self.btnTabRewards.SetEvent(lambda: self.__SwitchTab(1))
        self.btnTabRewards.Show()

        # Container for Missions View
        self.missionsContainer = ui.Bar()
        self.missionsContainer.SetParent(self.mainBox)
        self.missionsContainer.SetPosition(8, 98)
        self.missionsContainer.SetSize(680, 345)
        self.missionsContainer.SetColor(0x00000000)
        self.missionsContainer.Show()

        # Build 7 Mission Cards
        yPos = 0
        for mId in range(1, 8):
            card = ui.Bar()
            card.SetParent(self.missionsContainer)
            card.SetPosition(0, yPos)
            card.SetSize(680, 44)
            card.SetColor(uimodern.PanelColor("panel", 0x801e293b))
            card.Show()

            mName = ui.TextLine()
            mName.SetParent(card)
            mName.SetPosition(12, 6)
            mName.SetText(BP_MISSION_DATA.get(mId, f"Gorev {mId}"))
            mName.Show()

            mProg = ui.TextLine()
            mProg.SetParent(card)
            mProg.SetPosition(12, 24)
            mProg.SetText("Ilerleme: 0 / 100")
            mProg.Show()

            pBg = ui.Bar()
            pBg.SetParent(card)
            pBg.SetPosition(260, 16)
            pBg.SetSize(240, 12)
            pBg.SetColor(0xFF222222)
            pBg.Show()

            pBar = ui.Bar()
            pBar.SetParent(pBg)
            pBar.SetPosition(0, 0)
            pBar.SetSize(0, 12)
            pBar.SetColor(0xFF38bdf8)
            pBar.Show()

            expBadge = ui.TextLine()
            expBadge.SetParent(card)
            expBadge.SetPosition(520, 14)
            expBadge.SetText("+5,000 BP EXP")
            expBadge.Show()

            statusBadge = ui.TextLine()
            statusBadge.SetParent(card)
            statusBadge.SetPosition(610, 14)
            statusBadge.SetText("SURUYOR")
            statusBadge.Show()

            self.missionCards.append((card, mProg, pBar, statusBadge))
            yPos += 48

        # Container for Rewards View
        self.rewardsContainer = ui.Bar()
        self.rewardsContainer.SetParent(self.mainBox)
        self.rewardsContainer.SetPosition(8, 98)
        self.rewardsContainer.SetSize(680, 345)
        self.rewardsContainer.SetColor(0x00000000)
        self.rewardsContainer.Hide()

        # Build 10 Reward Rows (Paginated: Page 1 = 1-10, Page 2 = 11-20)
        yPos = 0
        for rIdx in range(10):
            row = ui.Bar()
            row.SetParent(self.rewardsContainer)
            row.SetPosition(0, yPos)
            row.SetSize(680, 32)
            row.SetColor(uimodern.PanelColor("panel", 0x801e293b))
            row.Show()

            tNum = ui.TextLine()
            tNum.SetParent(row)
            tNum.SetPosition(10, 8)
            tNum.SetText(f"Seviye {rIdx+1}")
            tNum.Show()

            freeTxt = ui.TextLine()
            freeTxt.SetParent(row)
            freeTxt.SetPosition(100, 8)
            freeTxt.SetText("Ucretsiz Odul")
            freeTxt.Show()

            btnClaimFree = ui.Button()
            btnClaimFree.SetParent(row)
            btnClaimFree.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
            btnClaimFree.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
            btnClaimFree.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
            uimodern.SetSystemDisabledVisual(btnClaimFree, "d:/ymir work/ui/public/small_button_03.sub")
            btnClaimFree.SetPosition(310, 6)
            btnClaimFree.SetText("Al")
            btnClaimFree.Show()

            premTxt = ui.TextLine()
            premTxt.SetParent(row)
            premTxt.SetPosition(390, 8)
            premTxt.SetText("VIP Odul")
            premTxt.Show()

            btnClaimPrem = ui.Button()
            btnClaimPrem.SetParent(row)
            btnClaimPrem.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
            btnClaimPrem.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
            btnClaimPrem.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
            uimodern.SetSystemDisabledVisual(btnClaimPrem, "d:/ymir work/ui/public/small_button_03.sub")
            btnClaimPrem.SetPosition(610, 6)
            btnClaimPrem.SetText("VIP Al")
            btnClaimPrem.Show()

            self.rewardRows.append((row, tNum, freeTxt, btnClaimFree, premTxt, btnClaimPrem))
            yPos += 34

        # Page Switch Buttons for Rewards
        self.btnPage1 = ui.Button()
        self.btnPage1.SetParent(self.rewardsContainer)
        self.btnPage1.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
        self.btnPage1.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
        self.btnPage1.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnPage1, "d:/ymir work/ui/public/small_button_03.sub")
        self.btnPage1.SetPosition(550, 315)
        self.btnPage1.SetText("1-10")
        self.btnPage1.SetEvent(lambda: self.__SwitchPage(0))
        self.btnPage1.Show()

        self.btnPage2 = ui.Button()
        self.btnPage2.SetParent(self.rewardsContainer)
        self.btnPage2.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
        self.btnPage2.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
        self.btnPage2.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnPage2, "d:/ymir work/ui/public/small_button_03.sub")
        self.btnPage2.SetPosition(610, 315)
        self.btnPage2.SetText("11-20")
        self.btnPage2.SetEvent(lambda: self.__SwitchPage(1))
        self.btnPage2.Show()

        # Bottom Action Bar
        self.btnClaimAll = ui.Button()
        self.btnClaimAll.SetParent(self.mainBox)
        self.btnClaimAll.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_01.sub"))
        self.btnClaimAll.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_02.sub"))
        self.btnClaimAll.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnClaimAll, "d:/ymir work/ui/public/large_button_03.sub")
        self.btnClaimAll.SetPosition(12, 452)
        self.btnClaimAll.SetText("Tum Odulleri Al")
        self.btnClaimAll.SetEvent(self.__OnClaimAll)
        self.btnClaimAll.Show()

        self.btnActivatePrem = ui.Button()
        self.btnActivatePrem.SetParent(self.mainBox)
        self.btnActivatePrem.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_01.sub"))
        self.btnActivatePrem.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_02.sub"))
        self.btnActivatePrem.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnActivatePrem, "d:/ymir work/ui/public/large_button_03.sub")
        self.btnActivatePrem.SetPosition(150, 452)
        self.btnActivatePrem.SetText("Premium Bileti Aktif Et")
        self.btnActivatePrem.SetEvent(self.__OnActivatePrem)
        self.btnActivatePrem.Show()

        self.footerHint = ui.TextLine()
        self.footerHint.SetParent(self.mainBox)
        self.footerHint.SetPosition(330, 460)
        self.footerHint.SetText("F10 ile pencereyi acip kapatabilirsiniz.")
        self.footerHint.Show()

    def __SwitchTab(self, tabIdx):
        self.activeTab = tabIdx
        if tabIdx == 0:
            self.missionsContainer.Show()
            self.rewardsContainer.Hide()
            self.btnTabMissions.Down()
            self.btnTabRewards.SetUp()
        else:
            self.missionsContainer.Hide()
            self.rewardsContainer.Show()
            self.btnTabMissions.SetUp()
            self.btnTabRewards.Down()
            self.__RefreshRewards()

    def __SwitchPage(self, pageIdx):
        self.tierPage = pageIdx
        self.__RefreshRewards()

    def __OnClaimAll(self):
        net.SendChatPacket("/battle_pass claim_all")

    def __OnActivatePrem(self):
        net.SendChatPacket("/battle_pass premium")

    def __ClaimTier(self, tier, isPrem):
        cmd = "/battle_pass claim_prem" if isPrem else "/battle_pass claim"
        net.SendChatPacket(f"{cmd} {tier}")

    def __RefreshRewards(self):
        startIdx = self.tierPage * 10
        for i in range(10):
            tIdx = startIdx + i
            if tIdx >= len(BP_TIER_DATA):
                break
            tData = BP_TIER_DATA[tIdx]
            tierNum = tData["tier"]
            row, tNum, freeTxt, btnClaimFree, premTxt, btnClaimPrem = self.rewardRows[i]

            tNum.SetText(f"Seviye {tierNum}")

            item.SelectItem(tData["free"][0])
            fName = item.GetItemName()
            uimodern.SetBoundedLabel(freeTxt, f"{fName} x{tData['free'][1]}", 200)
            if uimodern.ENABLED:
                btnClaimFree.SetToolTipText(f"{fName} x{tData['free'][1]}")

            item.SelectItem(tData["prem"][0])
            pName = item.GetItemName()
            uimodern.SetBoundedLabel(premTxt, f"{pName} x{tData['prem'][1]}", 210)
            if uimodern.ENABLED:
                btnClaimPrem.SetToolTipText(f"{pName} x{tData['prem'][1]}")

            # Free Claim Button state
            isFreeClaimed = (self.maskFree & (1 << tierNum)) != 0
            if isFreeClaimed:
                btnClaimFree.SetText("Alindi")
                btnClaimFree.Disable()
            elif self.curTier >= tierNum:
                btnClaimFree.SetText("Al")
                btnClaimFree.Enable()
                btnClaimFree.SetEvent(lambda t=tierNum: self.__ClaimTier(t, False))
            else:
                btnClaimFree.SetText("Kilitli")
                btnClaimFree.Disable()

            # Prem Claim Button state
            isPremClaimed = (self.maskPrem & (1 << tierNum)) != 0
            if isPremClaimed:
                btnClaimPrem.SetText("Alindi")
                btnClaimPrem.Disable()
            elif self.curTier >= tierNum and self.isPremium:
                btnClaimPrem.SetText("Al")
                btnClaimPrem.Enable()
                btnClaimPrem.SetEvent(lambda t=tierNum: self.__ClaimTier(t, True))
            else:
                btnClaimPrem.SetText("Kilitli")
                btnClaimPrem.Disable()

    def UpdateSummary(self, curTier, curExp, isPremium, maskFree, maskPrem):
        self.curTier = curTier
        self.curExp = curExp
        self.isPremium = isPremium
        self.maskFree = maskFree
        self.maskPrem = maskPrem

        self.tierLabel.SetText(f"Kademeler: Seviye {curTier} / 20")
        pct = min(1.0, float(curExp) / 35000.0)
        self.expBar.SetSize(int(415 * pct), 14)
        self.expText.SetText(f"{curExp} / 35000 EXP")

        if isPremium:
            self.premBadge.SetText("[VIP SURUM AKTIF]")
            self.btnActivatePrem.Disable()
        else:
            self.premBadge.SetText("[STANDART SURUM]")
            self.btnActivatePrem.Enable()

        if self.activeTab == 1:
            self.__RefreshRewards()

    def UpdateMission(self, mId, curProg, maxCount, expReward):
        self.missions[mId] = (curProg, maxCount, expReward)
        if 1 <= mId <= len(self.missionCards):
            card, mProg, pBar, statusBadge = self.missionCards[mId - 1]
            mProg.SetText(f"Ilerleme: {curProg} / {maxCount}")
            if maxCount > 0:
                pct = min(1.0, float(curProg) / float(maxCount))
                pBar.SetSize(int(240 * pct), 12)
            else:
                pBar.SetSize(0, 12)

            if curProg >= maxCount:
                statusBadge.SetText("TAMAMLANDI")
            else:
                statusBadge.SetText("SURUYOR")

    def Open(self):
        net.SendChatPacket("/battle_pass info")
        self.Show()
        self.SetTop()
        self.__SwitchTab(self.activeTab)

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True
