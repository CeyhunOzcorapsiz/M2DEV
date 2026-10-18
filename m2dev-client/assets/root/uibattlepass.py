# M2DEV / Rokin2 — Sezon Yolculuğu (D5.3). Everything shown comes from the server: the season,
# the tier rewards (share/conf/season_pass.txt) and the character's progress. Free track only.
import ui
import uimodern as uimodern
import net
import item

PERIOD_TAGS = {0: "Sezon", 1: "Günlük", 2: "Haftalık"}
MISSION_ROWS = 12
TIER_ROWS = 10

BattlePassBoard = uimodern.SystemBoardClass()


def SystemButton(parent, x, y, text, size="small"):
	button = ui.Button()
	button.SetParent(parent)
	base = "d:/ymir work/ui/public/%s_button_0%%d.sub" % size
	button.SetUpVisual(uimodern.SystemImage(base % 1))
	button.SetOverVisual(uimodern.SystemImage(base % 2))
	button.SetDownVisual(uimodern.SystemImage(base % 3))
	uimodern.SetSystemDisabledVisual(button, base % 3)
	button.SetPosition(x, y)
	button.SetText(text)
	button.Show()
	return button


def Text(parent, x, y, text=""):
	line = ui.TextLine()
	line.SetParent(parent)
	line.SetPosition(x, y)
	line.SetText(text)
	line.Show()
	return line


def Bar(parent, x, y, w, h, color):
	bar = ui.Bar()
	bar.SetParent(parent)
	bar.SetPosition(x, y)
	bar.SetSize(w, h)
	bar.SetColor(color)
	bar.Show()
	return bar


class BattlePassWindow(BattlePassBoard):
	def __init__(self):
		BattlePassBoard.__init__(self)
		self.seasonId = 0
		self.active = 0
		self.daysLeft = 0
		self.curTier = 0
		self.curExp = 0
		self.maskFree = 0
		self.tiers = {}          # tier -> (reqExp, vnum, count)
		self.missions = {}       # id -> (progress, target, exp, period, name)
		self.activeTab = 0
		self.tierPage = 0
		self.__BuildUI()

	def __del__(self):
		BattlePassBoard.__del__(self)

	def Destroy(self):
		self.Hide()

	def __BuildUI(self):
		self.SetSize(720, 540)
		self.SetCenterPosition()
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Sezon Yolculuğu")
		self.SetCloseEvent(self.Close)

		self.mainBox = Bar(self, 12, 35, 696, 492, uimodern.PanelColor("panel", 0xC0101520))
		self.headerBox = Bar(self.mainBox, 8, 8, 680, 55, uimodern.PanelColor("panel", 0x801e293b))
		self.titleLabel = Text(self.headerBox, 12, 8, "Sezon bilgisi bekleniyor...")
		self.freeBadge = Text(self.headerBox, 430, 8, "Tamamen ücretsiz")
		self.tierLabel = Text(self.headerBox, 12, 30, "Kademe 0")
		self.expBarBg = Bar(self.headerBox, 250, 30, 415, 14, 0xFF222222)
		self.expBar = Bar(self.expBarBg, 0, 0, 0, 14, 0xFFf59e0b)
		self.expText = Text(self.expBarBg, 140, -1, "")

		self.btnTabMissions = SystemButton(self.mainBox, 12, 68, "Görevler", "middle")
		self.btnTabMissions.SetEvent(ui.__mem_func__(self.__SwitchTab), 0)
		self.btnTabRewards = SystemButton(self.mainBox, 135, 68, "Ödüller", "middle")
		self.btnTabRewards.SetEvent(ui.__mem_func__(self.__SwitchTab), 1)

		self.missionsContainer = Bar(self.mainBox, 8, 98, 680, 345, 0x00000000)
		self.missionCards = []
		for index in range(MISSION_ROWS):
			card = Bar(self.missionsContainer, 0, index * 28, 680, 26, uimodern.PanelColor("panel", 0x801e293b))
			tag = Text(card, 10, 6)
			name = Text(card, 80, 6)
			progressBg = Bar(card, 300, 8, 200, 10, 0xFF222222)
			progressBar = Bar(progressBg, 0, 0, 0, 10, 0xFF38bdf8)
			progressText = Text(card, 510, 6)
			reward = Text(card, 610, 6)
			self.missionCards.append((card, tag, name, progressBar, progressText, reward))

		self.rewardsContainer = Bar(self.mainBox, 8, 98, 680, 345, 0x00000000)
		self.rewardsContainer.Hide()
		self.rewardRows = []
		for index in range(TIER_ROWS):
			row = Bar(self.rewardsContainer, 0, index * 31, 680, 29, uimodern.PanelColor("panel", 0x801e293b))
			tierText = Text(row, 10, 7)
			needText = Text(row, 100, 7)
			rewardText = Text(row, 230, 7)
			claim = SystemButton(row, 600, 4, "Al")
			self.rewardRows.append((row, tierText, needText, rewardText, claim))
		self.btnPage1 = SystemButton(self.rewardsContainer, 550, 318, "1-10")
		self.btnPage1.SetEvent(ui.__mem_func__(self.__SwitchPage), 0)
		self.btnPage2 = SystemButton(self.rewardsContainer, 610, 318, "11-20")
		self.btnPage2.SetEvent(ui.__mem_func__(self.__SwitchPage), 1)

		self.btnClaimAll = SystemButton(self.mainBox, 12, 452, "Tüm Ödülleri Al", "large")
		self.btnClaimAll.SetEvent(ui.__mem_func__(self.__OnClaimAll))
		self.footerHint = Text(self.mainBox, 150, 460, "Günlük görevler her gün, haftalık görevler pazartesi yenilenir.")

	def __SwitchTab(self, tabIdx):
		self.activeTab = tabIdx
		if tabIdx == 0:
			self.missionsContainer.Show()
			self.rewardsContainer.Hide()
		else:
			self.missionsContainer.Hide()
			self.rewardsContainer.Show()
			self.__RefreshRewards()

	def __SwitchPage(self, pageIdx):
		self.tierPage = pageIdx
		self.__RefreshRewards()

	def __OnClaimAll(self):
		net.SendChatPacket("/battle_pass claim_all")

	def __ClaimTier(self, tier):
		net.SendChatPacket("/battle_pass claim %d" % tier)

	def __MaxExp(self):
		return max([req for req, _, _ in self.tiers.values()] or [1])

	def __RefreshHeader(self):
		if not self.seasonId:
			self.titleLabel.SetText("Şu an tanımlı bir sezon yok.")
		elif self.active:
			self.titleLabel.SetText("Sezon %d   |   Bitimine %d gün" % (self.seasonId, self.daysLeft))
		else:
			self.titleLabel.SetText("Sezon %d kapalı" % self.seasonId)
		total = self.__MaxExp()
		self.tierLabel.SetText("Kademe %d / %d" % (self.curTier, len(self.tiers)))
		self.expBar.SetSize(int(415 * min(1.0, self.curExp / float(total))), 14)
		self.expText.SetText("%d / %d puan" % (self.curExp, total))

	def __RefreshMissions(self):
		ordered = sorted(self.missions.items(), key=lambda pair: (pair[1][3], pair[0]))
		for index, (card, tag, name, progressBar, progressText, reward) in enumerate(self.missionCards):
			if index >= len(ordered):
				card.Hide()
				continue
			missionId, (progress, target, exp, period, title) = ordered[index]
			tag.SetText(PERIOD_TAGS.get(period, ""))
			uimodern.SetBoundedLabel(name, title, 210)
			progressBar.SetSize(int(200 * min(1.0, progress / float(max(1, target)))), 10)
			progressText.SetText("%d / %d" % (progress, target) if progress < target else "Tamamlandı")
			reward.SetText("+%d" % exp)
			card.Show()

	def __RefreshRewards(self):
		for index, (row, tierText, needText, rewardText, claim) in enumerate(self.rewardRows):
			tier = self.tierPage * TIER_ROWS + index + 1
			if tier not in self.tiers:
				row.Hide()
				continue
			reqExp, vnum, count = self.tiers[tier]
			item.SelectItem(vnum)
			tierText.SetText("Kademe %d" % tier)
			needText.SetText("%d puan" % reqExp)
			uimodern.SetBoundedLabel(rewardText, "%s x%d" % (item.GetItemName(), count), 360)
			if self.maskFree & (1 << tier):
				claim.SetText("Alındı")
				claim.Disable()
			elif self.curTier >= tier and self.active:
				claim.SetText("Al")
				claim.Enable()
				claim.SetEvent(ui.__mem_func__(self.__ClaimTier), tier)
			else:
				claim.SetText("Kilitli")
				claim.Disable()
			row.Show()

	def UpdateSeason(self, seasonId, active, daysLeft):
		self.seasonId, self.active, self.daysLeft = seasonId, active, daysLeft
		self.tiers = {}
		self.__RefreshHeader()

	def UpdateTier(self, tier, reqExp, vnum, count):
		self.tiers[tier] = (reqExp, vnum, count)
		if self.activeTab == 1:
			self.__RefreshRewards()

	def UpdateSummary(self, curTier, curExp, isPremium, maskFree, maskPrem):
		self.curTier, self.curExp, self.maskFree = curTier, curExp, maskFree
		self.__RefreshHeader()
		if self.activeTab == 1:
			self.__RefreshRewards()

	def UpdateMission(self, mId, curProg, maxCount, expReward, period=0, name=""):
		self.missions[mId] = (curProg, maxCount, expReward, period, name or ("Görev %d" % mId))
		self.__RefreshMissions()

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
