# M2DEV — Modern Cross-Channel Offline Shop Window (Cevrimdisi Pazar & Piyasa)
import ui
import uimodern
import net
import item
import chat
import app
import player

def FormatMoney(amount):
    try:
        return f"{int(amount):,}".replace(",", ".") + " Yang"
    except Exception:
        return f"{amount} Yang"

def FormatDuration(seconds):
    if seconds <= 0:
        return "Suresi Doldu"
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    if days > 0:
        return f"{days} Gun {hours} Saat"
    elif hours > 0:
        return f"{hours} Saat {minutes} Dakika"
    else:
        return f"{minutes} Dakika"

class OfflineShopWindow(ui.BoardWithTitleBar):
    def __init__(self):
        ui.BoardWithTitleBar.__init__(self)
        self.activeTab = 0 # 0: My Shop, 1: Market Search
        self.hasShop = False
        self.earnedGold = 0
        self.remainSec = 0
        self.shopTitle = "Pazar"
        self.myItems = [] # list of (id, vnum, count, price)
        self.searchResults = [] # list of (id, owner_id, owner_name, shop_name, vnum, count, price)
        self.searchPage = 0
        self.myItemsPage = 0

        # Creation staging items: list of (pos, price)
        self.stagingItems = []

        self.__BuildUI()

    def __del__(self):
        ui.BoardWithTitleBar.__del__(self)

    def __BuildUI(self):
        self.SetSize(720, 540)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Ticaret Merkezi (F11)" if uimodern.ENABLED else "Cevrimdisi Pazar & Merkezi Piyasa (F11)")
        self.SetCloseEvent(self.Close)

        # Tab Buttons Container
        self.tabBox = ui.Bar()
        self.tabBox.SetParent(self)
        self.tabBox.SetPosition(12, 34)
        self.tabBox.SetSize(696, 32)
        self.tabBox.SetColor(uimodern.PanelColor("canvas", 0xC0101520))
        self.tabBox.Show()

        self.tabBtnMyShop = uimodern.CreateButton("secondary", "tab")
        self.tabBtnMyShop.SetParent(self.tabBox)
        self.tabBtnMyShop.SetPosition(8, 5)
        self.tabBtnMyShop.SetText("Pazar Yonetimi")
        self.tabBtnMyShop.SetEvent(lambda: self.__SwitchTab(0))
        self.tabBtnMyShop.Show()

        self.tabBtnMarket = uimodern.CreateButton("secondary", "tab")
        self.tabBtnMarket.SetParent(self.tabBox)
        self.tabBtnMarket.SetPosition(176 if uimodern.ENABLED else 106, 5)
        self.tabBtnMarket.SetText("Piyasa / Eşya Ara")
        self.tabBtnMarket.SetEvent(lambda: self.__SwitchTab(1))
        self.tabBtnMarket.Show()

        # Content Container
        self.contentBox = ui.Bar()
        self.contentBox.SetParent(self)
        self.contentBox.SetPosition(12, 70)
        self.contentBox.SetSize(696, 456)
        self.contentBox.SetColor(uimodern.PanelColor("canvas", 0xC00d1117))
        self.contentBox.Show()

        self.__BuildMyShopTab()
        self.__BuildMarketTab()
        self.__SwitchTab(0)

    # -------------------------------------------------------------
    # TAB 1: MY SHOP
    # -------------------------------------------------------------
    def __BuildMyShopTab(self):
        self.myShopContainer = ui.Window()
        self.myShopContainer.SetParent(self.contentBox)
        self.myShopContainer.SetPosition(0, 0)
        self.myShopContainer.SetSize(696, 456)
        self.myShopContainer.Show()

        # Header Info Card
        self.statusCard = ui.Bar()
        self.statusCard.SetParent(self.myShopContainer)
        self.statusCard.SetPosition(10, 10)
        self.statusCard.SetSize(676, 75)
        self.statusCard.SetColor(uimodern.PanelColor("panel", 0x801e293b))
        self.statusCard.Show()

        self.shopStatusText = ui.TextLine()
        self.shopStatusText.SetParent(self.statusCard)
        self.shopStatusText.SetPosition(12, 10)
        self.shopStatusText.SetText("Durum: Bilgi Bekleniyor...")
        self.shopStatusText.Show()

        self.shopNameText = ui.TextLine()
        self.shopNameText.SetParent(self.statusCard)
        self.shopNameText.SetPosition(12, 30)
        self.shopNameText.SetText("Pazar Adi: -")
        self.shopNameText.Show()

        self.shopTimeText = ui.TextLine()
        self.shopTimeText.SetParent(self.statusCard)
        self.shopTimeText.SetPosition(12, 50)
        self.shopTimeText.SetText("Kalan Sure: -")
        self.shopTimeText.Show()

        # Earned Gold Box
        self.goldBox = ui.Bar()
        self.goldBox.SetParent(self.statusCard)
        self.goldBox.SetPosition(340, 8)
        self.goldBox.SetSize(325, 59)
        self.goldBox.SetColor(uimodern.PanelColor("input", 0x800f172a))
        self.goldBox.Show()

        self.goldLabel = ui.TextLine()
        self.goldLabel.SetParent(self.goldBox)
        self.goldLabel.SetPosition(10, 8)
        self.goldLabel.SetText("Kasadaki Yang:")
        self.goldLabel.Show()

        self.goldValText = ui.TextLine()
        self.goldValText.SetParent(self.goldBox)
        self.goldValText.SetPosition(10, 28)
        self.goldValText.SetText("0 Yang")
        self.goldValText.Show()

        self.btnWithdraw = uimodern.CreateButton("primary", "middle")
        self.btnWithdraw.SetParent(self.goldBox)
        self.btnWithdraw.SetPosition(220, 16)
        self.btnWithdraw.SetText("Yang Cek")
        self.btnWithdraw.SetEvent(self.__OnWithdrawGold)
        self.btnWithdraw.Show()

        # Action Buttons for My Shop
        self.btnCloseShop = uimodern.CreateButton("danger", "large")
        self.btnCloseShop.SetParent(self.myShopContainer)
        self.btnCloseShop.SetPosition(562 if uimodern.ENABLED else 586, 92)
        self.btnCloseShop.SetText("Pazari Kapat")
        self.btnCloseShop.SetEvent(self.__OnCloseShop)
        self.btnCloseShop.Show()

        # My Shop Items List Box
        self.myItemsBox = ui.Bar()
        self.myItemsBox.SetParent(self.myShopContainer)
        self.myItemsBox.SetPosition(10, 125)
        self.myItemsBox.SetSize(676, 320)
        self.myItemsBox.SetColor(uimodern.PanelColor("panel", 0x80161e2e))
        self.myItemsBox.Show()

        self.myItemsListTitle = ui.TextLine()
        self.myItemsListTitle.SetParent(self.myItemsBox)
        self.myItemsListTitle.SetPosition(12, 8)
        self.myItemsListTitle.SetText("Pazarinizda Satisa Sunulan Esyalar")
        self.myItemsListTitle.Show()

        self.myItemRows = []
        for i in range(6):
            rowBar = ui.Bar()
            rowBar.SetParent(self.myItemsBox)
            rowBar.SetPosition(10, 32 + i * 46)
            rowBar.SetSize(656, 42)
            rowBar.SetColor(uimodern.PanelColor("input", 0x600f172a))
            rowBar.Show()

            nameLabel = ui.TextLine()
            nameLabel.SetParent(rowBar)
            nameLabel.SetPosition(10, 12)
            nameLabel.SetText("")
            nameLabel.Show()

            countLabel = ui.TextLine()
            countLabel.SetParent(rowBar)
            countLabel.SetPosition(320, 12)
            countLabel.SetText("")
            countLabel.Show()

            priceLabel = ui.TextLine()
            priceLabel.SetParent(rowBar)
            priceLabel.SetPosition(440, 12)
            priceLabel.SetText("")
            priceLabel.Show()

            self.myItemRows.append({"bar": rowBar, "name": nameLabel, "count": countLabel, "price": priceLabel})

        # New Shop Creation Sub-Panel (shown when hasShop == False)
        self.createShopBox = ui.Bar()
        self.createShopBox.SetParent(self.myShopContainer)
        self.createShopBox.SetPosition(10, 95)
        self.createShopBox.SetSize(676, 350)
        self.createShopBox.SetColor(uimodern.PanelColor("panel", 0xD0111827))
        self.createShopBox.Hide()

        self.createTitleLbl = ui.TextLine()
        self.createTitleLbl.SetParent(self.createShopBox)
        self.createTitleLbl.SetPosition(15, 12)
        self.createTitleLbl.SetText("Yeni Cevrimdisi Pazar Kurulumu")
        self.createTitleLbl.Show()

        self.descLbl1 = ui.TextLine()
        self.descLbl1.SetParent(self.createShopBox)
        self.descLbl1.SetPosition(15, 36)
        self.descLbl1.SetText("Pazar basligini belirleyin ve satisa sunacaginiz esyalari ekleyin.")
        self.descLbl1.Show()

        # Shop Name EditLine
        self.inputNameBar = ui.Bar()
        self.inputNameBar.SetParent(self.createShopBox)
        self.inputNameBar.SetPosition(15, 65)
        self.inputNameBar.SetSize(280, 26)
        self.inputNameBar.SetColor(uimodern.PanelColor("raised", 0x80334155))
        self.inputNameBar.Show()

        self.inputName = ui.EditLine()
        self.inputName.SetParent(self.inputNameBar)
        self.inputName.SetPosition(6, 5)
        self.inputName.SetSize(268, 16)
        self.inputName.SetMax(24)
        self.inputName.SetText("Ticaret Pazari")
        self.inputName.Show()

        # Add Item Section
        self.addSectionLbl = ui.TextLine()
        self.addSectionLbl.SetParent(self.createShopBox)
        self.addSectionLbl.SetPosition(15, 105)
        self.addSectionLbl.SetText("Esya Ekle: Envanter Yuvasi (0-179) ve Yang Fiyati:")
        self.addSectionLbl.Show()

        # Slot Input
        self.inputSlotBar = ui.Bar()
        self.inputSlotBar.SetParent(self.createShopBox)
        self.inputSlotBar.SetPosition(15, 130)
        self.inputSlotBar.SetSize(80, 26)
        self.inputSlotBar.SetColor(uimodern.PanelColor("raised", 0x80334155))
        self.inputSlotBar.Show()

        self.inputSlot = ui.EditLine()
        self.inputSlot.SetParent(self.inputSlotBar)
        self.inputSlot.SetPosition(6, 5)
        self.inputSlot.SetSize(68, 16)
        self.inputSlot.SetMax(3)
        self.inputSlot.SetText("0")
        self.inputSlot.Show()

        # Price Input
        self.inputPriceBar = ui.Bar()
        self.inputPriceBar.SetParent(self.createShopBox)
        self.inputPriceBar.SetPosition(105, 130)
        self.inputPriceBar.SetSize(190, 26)
        self.inputPriceBar.SetColor(uimodern.PanelColor("raised", 0x80334155))
        self.inputPriceBar.Show()

        self.inputPrice = ui.EditLine()
        self.inputPrice.SetParent(self.inputPriceBar)
        self.inputPrice.SetPosition(6, 5)
        self.inputPrice.SetSize(178, 16)
        self.inputPrice.SetMax(15)
        self.inputPrice.SetText("1000000")
        self.inputPrice.Show()

        self.btnAddStaging = uimodern.CreateButton("secondary", "middle")
        self.btnAddStaging.SetParent(self.createShopBox)
        self.btnAddStaging.SetPosition(305, 130)
        self.btnAddStaging.SetText("Listeye Ekle")
        self.btnAddStaging.SetEvent(self.__OnAddStagingItem)
        self.btnAddStaging.Show()

        # Staging List display
        self.stagingBox = ui.Bar()
        self.stagingBox.SetParent(self.createShopBox)
        self.stagingBox.SetPosition(15, 168)
        self.stagingBox.SetSize(646, 128)
        self.stagingBox.SetColor(uimodern.PanelColor("input", 0x600f172a))
        self.stagingBox.Show()

        self.stagingInfoText = ui.TextLine()
        self.stagingInfoText.SetParent(self.stagingBox)
        self.stagingInfoText.SetPosition(10, 8)
        self.stagingInfoText.SetText("Listelenen Esyalar (0 adet):")
        self.stagingInfoText.Show()

        self.stagingItemsLabel = ui.TextLine()
        self.stagingItemsLabel.SetParent(self.stagingBox)
        self.stagingItemsLabel.SetPosition(10, 32)
        self.stagingItemsLabel.SetText("Henuz esya eklenmedi.")
        self.stagingItemsLabel.Show()

        # Open Shop Button
        self.btnOpenShop = uimodern.CreateButton("primary", "large")
        self.btnOpenShop.SetParent(self.createShopBox)
        self.btnOpenShop.SetPosition(260, 306)
        self.btnOpenShop.SetText("Pazari Kur")
        self.btnOpenShop.SetEvent(self.__OnSubmitOpenShop)
        self.btnOpenShop.Show()

    # -------------------------------------------------------------
    # TAB 2: MARKET SEARCH & BUY
    # -------------------------------------------------------------
    def __BuildMarketTab(self):
        self.marketContainer = ui.Window()
        self.marketContainer.SetParent(self.contentBox)
        self.marketContainer.SetPosition(0, 0)
        self.marketContainer.SetSize(696, 456)
        self.marketContainer.Hide()

        # Search Bar Box
        self.searchBar = ui.Bar()
        self.searchBar.SetParent(self.marketContainer)
        self.searchBar.SetPosition(10, 10)
        self.searchBar.SetSize(676, 40)
        self.searchBar.SetColor(uimodern.PanelColor("panel", 0x801e293b))
        self.searchBar.Show()

        self.searchEditBar = ui.Bar()
        self.searchEditBar.SetParent(self.searchBar)
        self.searchEditBar.SetPosition(12, 8)
        self.searchEditBar.SetSize(280, 24)
        self.searchEditBar.SetColor(uimodern.PanelColor("raised", 0x80334155))
        self.searchEditBar.Show()

        self.searchEdit = ui.EditLine()
        self.searchEdit.SetParent(self.searchEditBar)
        self.searchEdit.SetPosition(6, 4)
        self.searchEdit.SetSize(268, 16)
        self.searchEdit.SetMax(32)
        self.searchEdit.SetText("")
        self.searchEdit.SetReturnEvent(self.__OnSearchClick)
        self.searchEdit.Show()

        self.btnSearch = uimodern.CreateButton("primary", "middle")
        self.btnSearch.SetParent(self.searchBar)
        self.btnSearch.SetPosition(302, 8)
        self.btnSearch.SetText("Esya Ara")
        self.btnSearch.SetEvent(self.__OnSearchClick)
        self.btnSearch.Show()

        self.btnRefresh = uimodern.CreateButton("secondary", "large")
        self.btnRefresh.SetParent(self.searchBar)
        self.btnRefresh.SetPosition(550 if uimodern.ENABLED else 570, 8)
        self.btnRefresh.SetText("Tumunu Listele")
        self.btnRefresh.SetEvent(self.__OnRefreshClick)
        self.btnRefresh.Show()

        # Search Results Table
        self.resultsBox = ui.Bar()
        self.resultsBox.SetParent(self.marketContainer)
        self.resultsBox.SetPosition(10, 58)
        self.resultsBox.SetSize(676, 388)
        self.resultsBox.SetColor(uimodern.PanelColor("panel", 0x80161e2e))
        self.resultsBox.Show()

        # Table Header
        self.headerBar = ui.Bar()
        self.headerBar.SetParent(self.resultsBox)
        self.headerBar.SetPosition(6, 6)
        self.headerBar.SetSize(664, 25)
        self.headerBar.SetColor(uimodern.PanelColor("input", 0x900f172a))
        self.headerBar.Show()

        col1 = ui.TextLine()
        col1.SetParent(self.headerBar)
        col1.SetPosition(10, 5)
        col1.SetText("Esya Adi & Adet")
        col1.Show()

        col2 = ui.TextLine()
        col2.SetParent(self.headerBar)
        col2.SetPosition(230, 5)
        col2.SetText("Satici")
        col2.Show()

        col3 = ui.TextLine()
        col3.SetParent(self.headerBar)
        col3.SetPosition(350, 5)
        col3.SetText("Pazar Adi")
        col3.Show()

        col4 = ui.TextLine()
        col4.SetParent(self.headerBar)
        col4.SetPosition(480, 5)
        col4.SetText("Fiyat")
        col4.Show()

        col5 = ui.TextLine()
        col5.SetParent(self.headerBar)
        col5.SetPosition(595, 5)
        col5.SetText("Islem")
        col5.Show()

        self.tableHeaders = [col1, col2, col3, col4, col5]
        col4.SetPosition(430, 5)

        self.historyLine = ui.TextLine()
        self.historyLine.SetParent(self.resultsBox)
        self.historyLine.SetPosition(10, 372)
        self.historyLine.SetText("")
        self.historyLine.Show()
        self.historySequence = 0

        # 7 Result Rows
        self.searchRows = []
        for i in range(7):
            rBar = ui.Bar()
            rBar.SetParent(self.resultsBox)
            rBar.SetPosition(6, 36 + i * 48)
            rBar.SetSize(664, 44)
            rBar.SetColor(uimodern.PanelColor("input", 0x600f172a))
            rBar.Show()

            itemLbl = ui.TextLine()
            itemLbl.SetParent(rBar)
            itemLbl.SetPosition(10, 14)
            itemLbl.SetText("")
            itemLbl.Show()

            sellerLbl = ui.TextLine()
            sellerLbl.SetParent(rBar)
            sellerLbl.SetPosition(230, 14)
            sellerLbl.SetText("")
            sellerLbl.Show()

            shopLbl = ui.TextLine()
            shopLbl.SetParent(rBar)
            shopLbl.SetPosition(350, 14)
            shopLbl.SetText("")
            shopLbl.Show()

            priceLbl = ui.TextLine()
            priceLbl.SetParent(rBar)
            priceLbl.SetPosition(430, 14)
            priceLbl.SetText("")
            priceLbl.Show()

            btnBuy = uimodern.CreateButton("primary", "compact")
            btnBuy.SetParent(rBar)
            btnBuy.SetPosition(585, 10)
            btnBuy.SetText("Satin Al")
            btnBuy.Hide()

            # Pazar Aynası+: per-day median and volume of past sales for this item.
            btnHistory = uimodern.CreateButton("secondary", "compact")
            btnHistory.SetParent(rBar)
            btnHistory.SetPosition(515, 10)
            btnHistory.SetText("Gecmis")
            btnHistory.Hide()

            self.searchRows.append({
                "bar": rBar,
                "item": itemLbl,
                "seller": sellerLbl,
                "shop": shopLbl,
                "price": priceLbl,
                "btn": btnBuy,
                "history": btnHistory,
                "data": None
            })

    # -------------------------------------------------------------
    # TAB CONTROLS & ACTIONS
    # -------------------------------------------------------------
    def __SwitchTab(self, tabIdx):
        self.activeTab = tabIdx
        if hasattr(net,"SetShopEditor") and self.IsShow():
            net.SetShopEditor(tabIdx==0)
        if uimodern.ENABLED:
            active = self.tabBtnMyShop if tabIdx == 0 else self.tabBtnMarket
            inactive = self.tabBtnMarket if tabIdx == 0 else self.tabBtnMyShop
            active.SetSelected(True)
            inactive.SetSelected(False)
        if tabIdx == 0:
            self.myShopContainer.Show()
            self.marketContainer.Hide()
            self.__RequestMyInfo()
        else:
            self.myShopContainer.Hide()
            self.marketContainer.Show()
            self.__OnRefreshClick()

    def __RequestMyInfo(self):
        if hasattr(net, "SendOfflineShopInfo"):
            net.SendOfflineShopInfo()

    def __OnWithdrawGold(self):
        net.SendChatPacket("/offline_shop withdraw")

    def __OnCloseShop(self):
        net.SendChatPacket("/offline_shop close")

    def __OnSearchClick(self):
        kw = self.searchEdit.GetText().strip()
        if hasattr(net, "SendOfflineShopSearch"):
            net.SendOfflineShopSearch(kw)

    def __OnRefreshClick(self):
        if hasattr(net, "SendOfflineShopSearch"):
            net.SendOfflineShopSearch("")

    def __OnAddStagingItem(self):
        try:
            slot = int(self.inputSlot.GetText())
            price = int(self.inputPrice.GetText())
            if slot < 0 or slot >= 180:
                chat.AppendChat(chat.CHAT_TYPE_INFO, "[Pazar] Gecersiz envanter slotu (0-179 arasi olmalidir).")
                return
            if price <= 0:
                chat.AppendChat(chat.CHAT_TYPE_INFO, "[Pazar] Fiyat 0'dan buyuk olmalidir.")
                return

            vnum = player.GetItemIndex(slot)
            if vnum == 0:
                chat.AppendChat(chat.CHAT_TYPE_INFO, f"[Pazar] Envanter {slot}. yuvada esya bulunmuyor!")
                return

            item.SelectItem(vnum)
            itemName = item.GetItemName()
            self.stagingItems.append((slot, price, itemName))
            chat.AppendChat(chat.CHAT_TYPE_INFO, f"[Pazar] {itemName} (Yuva {slot}) {FormatMoney(price)} fiyatiyla listeye eklendi.")
            self.__UpdateStagingDisplay()
        except Exception as e:
            chat.AppendChat(chat.CHAT_TYPE_INFO, f"[Pazar] Hata: {e}")

    def __UpdateStagingDisplay(self):
        self.stagingInfoText.SetText(f"Listelenen Esyalar ({len(self.stagingItems)} adet):")
        lines = []
        for s, p, name in self.stagingItems[-3:]:
            lines.append(f"• Yuva {s}: {name} -> {FormatMoney(p)}")
        self.stagingItemsLabel.SetText("\n".join(lines) if lines else "Henuz esya eklenmedi.")

    def __OnSubmitOpenShop(self):
        if not self.stagingItems:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Pazar] Satisa sunmak icin en az bir esya eklemelisiniz.")
            return

        title = self.inputName.GetText().strip()
        if not title:
            title = "Ticaret Pazari"

        formattedTitle = title.replace(" ", "_")
        itemPairs = [f"{s}:{p}" for s, p, _ in self.stagingItems]
        cmd = f"/offline_shop open {formattedTitle} {','.join(itemPairs)}"
        net.SendChatPacket(cmd)
        self.stagingItems = []
        self.__UpdateStagingDisplay()

    def __BuyItem(self, ownerId, itemId):
        net.SendChatPacket(f"/offline_shop buy {ownerId} {itemId}")

    # -------------------------------------------------------------
    # SERVER RESPONSE HANDLERS
    # -------------------------------------------------------------
    def SetMyInfo(self, hasShop, earnedGold, remainSec, shopTitle):
        self.hasShop = bool(hasShop)
        self.earnedGold = earnedGold
        self.remainSec = remainSec
        self.shopTitle = shopTitle

        if self.hasShop:
            self.shopStatusText.SetText("Durum: AKTIF (Açık)")
            self.shopNameText.SetText(f"Pazar Adi: {self.shopTitle}")
            self.shopTimeText.SetText(f"Kalan Sure: {FormatDuration(remainSec)}")
            self.goldValText.SetText(FormatMoney(earnedGold))
            self.createShopBox.Hide()
            self.myItemsBox.Show()
            self.btnCloseShop.Show()
            self.myItems = []
            self.__RefreshMyItemsTable()
        else:
            self.shopStatusText.SetText("Durum: KAPALI (Pazar Yok)")
            self.shopNameText.SetText("Pazar Adi: Yok")
            self.shopTimeText.SetText("Kalan Sure: -")
            self.goldValText.SetText(FormatMoney(earnedGold))
            self.createShopBox.Show()
            self.myItemsBox.Hide()
            self.btnCloseShop.Hide()
            self.myItems = []
            self.__RefreshMyItemsTable()

    def AddMyItem(self, itemId, vnum, count, price):
        self.myItems.append((itemId, vnum, count, price))
        self.__RefreshMyItemsTable()

    def __RefreshMyItemsTable(self):
        for i, row in enumerate(self.myItemRows):
            if i < len(self.myItems):
                _, vnum, count, price = self.myItems[i]
                item.SelectItem(vnum)
                itemName = item.GetItemName()
                row["name"].SetText(f"{itemName}")
                row["count"].SetText(f"x{count} Adet")
                row["price"].SetText(FormatMoney(price))
                row["bar"].Show()
            else:
                row["name"].SetText("")
                row["count"].SetText("")
                row["price"].SetText("")
                row["bar"].Hide()

    def ClearSearchResults(self):
        self.searchResults = []
        self.__RefreshSearchResults()

    def AddSearchResult(self, itemId, ownerId, ownerName, shopName, vnum, count, price):
        self.searchResults.append((itemId, ownerId, ownerName, shopName.replace("_", " "), vnum, count, price))
        self.__RefreshSearchResults()

    def __RefreshSearchResults(self):
        for i, r in enumerate(self.searchRows):
            if i < len(self.searchResults):
                itemId, ownerId, ownerName, shopName, vnum, count, price = self.searchResults[i]
                item.SelectItem(vnum)
                itemName = item.GetItemName()
                r["item"].SetText(f"{itemName} x{count}")
                r["seller"].SetText(ownerName)
                r["shop"].SetText(shopName)
                r["price"].SetText(FormatMoney(price))
                r["btn"].SetEvent(lambda o=ownerId, itm=itemId: self.__BuyItem(o, itm))
                r["btn"].Show()
                if getattr(app, "ENABLE_MARKET_HISTORY", 0):
                    r["history"].SetEvent(lambda v=vnum: self.__RequestHistory(v))
                    r["history"].Show()
                r["bar"].Show()
            else:
                r["item"].SetText("")
                r["seller"].SetText("")
                r["shop"].SetText("")
                r["price"].SetText("")
                r["btn"].Hide()
                r["history"].Hide()
                r["bar"].Hide()

    def __RequestHistory(self, vnum):
        if not hasattr(net, "SendMarketHistory") or self.historySequence >= 0xFFFFFFFF:
            return
        # One 30-day query (the server allows one per second); the 7-day view is derived from it.
        self.historySequence += 1
        self.historyVnum = vnum
        net.SendMarketHistory(self.historySequence, vnum, 30)
        item.SelectItem(vnum)
        self.historyLine.SetText("%s: fiyat gecmisi isteniyor..." % item.GetItemName())

    def SetMarketHistory(self, vnum, days, entries):
        """entries: (daysAgo, volume, median unit price) per day with sales."""
        if vnum != getattr(self, "historyVnum", 0):
            return
        def summary(span):
            rows = [e for e in entries if e[0] < span]
            volume = sum(e[1] for e in rows)
            # Median of the daily medians, weighted by each day's volume.
            prices = sorted(e[2] for e in rows for _ in range(max(1, min(e[1], 1000))))
            median = prices[(len(prices) - 1) // 2] if prices else 0
            return "%d gun: %s" % (span, ("medyan %s, %d satis" % (FormatMoney(median), volume)) if volume else "satis yok")
        item.SelectItem(vnum)
        self.historyLine.SetText("%s birim fiyat · %s · %s" % (item.GetItemName(), summary(7), summary(days)))

    # -------------------------------------------------------------
    # WINDOW LIFECYCLE
    # -------------------------------------------------------------
    def Open(self):
        self.Show()
        self.SetTop()
        self.__SwitchTab(self.activeTab)

    def Close(self):
        if hasattr(net,"SetShopEditor"):
            net.SetShopEditor(False)
        self.Hide()

    def Destroy(self):
        self.Close()
        ui.BoardWithTitleBar.Destroy(self)

    def OnPressEscapeKey(self):
        self.Close()
        return True
