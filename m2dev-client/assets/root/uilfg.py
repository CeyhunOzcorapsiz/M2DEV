# -*- coding: utf-8 -*-
"""
uilfg.py - Zindan Grup Bulucu ve LFG Lobisi (D2.2)
Zindanlar için takım arama, lobi kurma, rol seçimi ve doğrudan parti oluşturma arayüzü.
"""
import ui
import player
import net
import wndMgr
import chat

DUNGEONS = [
    {"id": "tower", "name": "Şeytan Kulesi", "min_lvl": 40, "icon": "💀", "max_party": 8},
    {"id": "baroness", "name": "Örümcek Barones İni", "min_lvl": 50, "icon": "🕷️", "max_party": 8},
    {"id": "catacomb", "name": "Şeytan Katakombu", "min_lvl": 75, "icon": "🗝️", "max_party": 8},
    {"id": "dragon", "name": "Kristal Oda (Beran-Setaou)", "min_lvl": 75, "icon": "🐉", "max_party": 8},
    {"id": "nemere", "name": "Nemere Gözetleme Kulesi", "min_lvl": 100, "icon": "❄️", "max_party": 8},
    {"id": "razador", "name": "Razadör Alev Mağarası", "min_lvl": 100, "icon": "🔥", "max_party": 8},
    {"id": "ancient", "name": "Kadim Geçit Zindanları", "min_lvl": 120, "icon": "🌀", "max_party": 8},
]

ROLES = ["🌐 Herhangi", "🛡️ Tank", "⚔️ Hasar (DPS)", "💖 Şifacı / Destek"]

# Shared active lobby registry
ACTIVE_LOBBIES = [
    {
        "id": 1, "dungeon_name": "Kristal Oda (Beran-Setaou)", "host_name": "[KR]Savasci",
        "min_lvl": 75, "role": "💖 Şifacı / Destek", "cur_members": 5, "max_members": 8,
        "note": "Kıvrıklar hazır, Şaman/Kritikçi aranıyor!"
    },
    {
        "id": 2, "dungeon_name": "Şeytan Kulesi", "host_name": "DemirciUstasi",
        "min_lvl": 40, "role": "🌐 Herhangi", "cur_members": 3, "max_members": 8,
        "note": "9. Kat Azrail tırmanışı, hızlı farm."
    },
    {
        "id": 3, "dungeon_name": "Örümcek Barones İni", "host_name": "ZehirliOkcu",
        "min_lvl": 50, "role": "🛡️ Tank", "cur_members": 4, "max_members": 8,
        "note": "Geçit biletleri tam, sağlam tank aranır."
    },
]

class LFGWindow(ui.Window):
    def __init__(self, interface=None):
        ui.Window.__init__(self)
        self.interface = interface
        self.selectedTab = 0
        self.selectedDungeonIdx = 0
        self.selectedRoleIdx = 0
        self.__BuildUI()

    def __del__(self):
        ui.Window.__del__(self)

    def Destroy(self):
        self.Hide()

    def __BuildUI(self):
        WIDTH = 680
        HEIGHT = 480
        self.SetSize(WIDTH, HEIGHT)
        self.SetPosition((wndMgr.GetScreenWidth() - WIDTH) // 2, (wndMgr.GetScreenHeight() - HEIGHT) // 2)
        self.AddFlag("movable")
        self.AddFlag("float")

        # Board
        self.board = ui.Bar()
        self.board.SetParent(self)
        self.board.SetPosition(0, 0)
        self.board.SetSize(WIDTH, HEIGHT)
        self.board.SetColor(0xF00D121B)
        self.board.Show()

        # Header Bar
        self.headerBar = ui.Bar()
        self.headerBar.SetParent(self)
        self.headerBar.SetPosition(2, 2)
        self.headerBar.SetSize(WIDTH - 4, 34)
        self.headerBar.SetColor(0xCC1A233A)
        self.headerBar.Show()

        self.titleText = ui.TextLine()
        self.titleText.SetParent(self.headerBar)
        self.titleText.SetPosition(16, 8)
        self.titleText.SetText("ZİNDAN GRUP BULUCU (LFG LOBİSİ)")
        self.titleText.SetFontColor(0.4, 0.85, 1.0)
        self.titleText.Show()

        self.btnClose = ui.Button()
        self.btnClose.SetParent(self.headerBar)
        self.btnClose.SetPosition(WIDTH - 30, 8)
        self.btnClose.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
        self.btnClose.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
        self.btnClose.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
        self.btnClose.SetEvent(self.Close)
        self.btnClose.Show()

        # Tabs Strip
        self.tabStrip = ui.Bar()
        self.tabStrip.SetParent(self)
        self.tabStrip.SetPosition(12, 42)
        self.tabStrip.SetSize(WIDTH - 24, 32)
        self.tabStrip.SetColor(0x88182236)
        self.tabStrip.Show()

        self.btnTabBrowse = ui.Button()
        self.btnTabBrowse.SetParent(self.tabStrip)
        self.btnTabBrowse.SetPosition(6, 4)
        self.btnTabBrowse.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnTabBrowse.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnTabBrowse.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnTabBrowse.SetText("Açık Lobiler")
        self.btnTabBrowse.SetEvent(lambda: self.__SwitchTab(0))
        self.btnTabBrowse.Show()

        self.btnTabCreate = ui.Button()
        self.btnTabCreate.SetParent(self.tabStrip)
        self.btnTabCreate.SetPosition(160, 4)
        self.btnTabCreate.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnTabCreate.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnTabCreate.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnTabCreate.SetText("+ Yeni Lobi Kur")
        self.btnTabCreate.SetEvent(lambda: self.__SwitchTab(1))
        self.btnTabCreate.Show()

        # Page 0: Browse Lobbies Container
        self.browsePage = ui.Window()
        self.browsePage.SetParent(self)
        self.browsePage.SetPosition(12, 80)
        self.browsePage.SetSize(WIDTH - 24, 350)
        self.browsePage.Show()

        self.tableHeader = ui.Bar()
        self.tableHeader.SetParent(self.browsePage)
        self.tableHeader.SetPosition(0, 0)
        self.tableHeader.SetSize(WIDTH - 24, 26)
        self.tableHeader.SetColor(0xAA141C2B)
        self.tableHeader.Show()

        headers = [("Hedef Zindan", 14), ("Lider", 200), ("Seviye", 300), ("Aranan Rol", 370), ("Üye", 480), ("İşlem", 550)]
        for hText, hX in headers:
            lbl = ui.TextLine()
            lbl.SetParent(self.tableHeader)
            lbl.SetPosition(hX, 6)
            lbl.SetText(hText)
            lbl.SetFontColor(0.7, 0.75, 0.85)
            lbl.Show()

        # Lobby Rows
        self.lobbyRows = []
        for i in range(5):
            rowBox = ui.Bar()
            rowBox.SetParent(self.browsePage)
            rowBox.SetPosition(0, 32 + (i * 60))
            rowBox.SetSize(WIDTH - 24, 54)
            rowBox.SetColor(0x77141C2B)
            rowBox.Show()

            lblDung = ui.TextLine()
            lblDung.SetParent(rowBox)
            lblDung.SetPosition(14, 8)
            lblDung.SetText("")
            lblDung.SetFontColor(0.9, 0.95, 1.0)
            lblDung.Show()

            lblNote = ui.TextLine()
            lblNote.SetParent(rowBox)
            lblNote.SetPosition(14, 28)
            lblNote.SetText("")
            lblNote.SetFontColor(0.65, 0.7, 0.8)
            lblNote.Show()

            lblHost = ui.TextLine()
            lblHost.SetParent(rowBox)
            lblHost.SetPosition(200, 16)
            lblHost.SetText("")
            lblHost.SetFontColor(1.0, 0.8, 0.3)
            lblHost.Show()

            lblLvl = ui.TextLine()
            lblLvl.SetParent(rowBox)
            lblLvl.SetPosition(305, 16)
            lblLvl.SetText("")
            lblLvl.SetFontColor(0.8, 0.85, 0.9)
            lblLvl.Show()

            lblRole = ui.TextLine()
            lblRole.SetParent(rowBox)
            lblRole.SetPosition(370, 16)
            lblRole.SetText("")
            lblRole.SetFontColor(0.3, 0.9, 0.5)
            lblRole.Show()

            lblCount = ui.TextLine()
            lblCount.SetParent(rowBox)
            lblCount.SetPosition(485, 16)
            lblCount.SetText("")
            lblCount.SetFontColor(1.0, 1.0, 1.0)
            lblCount.Show()

            btnJoin = ui.Button()
            btnJoin.SetParent(rowBox)
            btnJoin.SetPosition(545, 12)
            btnJoin.SetUpVisual("d:/ymir work/ui/public/small_button_01.sub")
            btnJoin.SetOverVisual("d:/ymir work/ui/public/small_button_02.sub")
            btnJoin.SetDownVisual("d:/ymir work/ui/public/small_button_03.sub")
            btnJoin.SetText("Katıl")
            btnJoin.Show()

            self.lobbyRows.append({
                "box": rowBox, "dung": lblDung, "note": lblNote,
                "host": lblHost, "lvl": lblLvl, "role": lblRole,
                "count": lblCount, "btn": btnJoin
            })

        # Page 1: Create Lobby Container
        self.createPage = ui.Window()
        self.createPage.SetParent(self)
        self.createPage.SetPosition(12, 80)
        self.createPage.SetSize(WIDTH - 24, 350)
        self.createPage.Hide()

        self.lblSelectDung = ui.TextLine()
        self.lblSelectDung.SetParent(self.createPage)
        self.lblSelectDung.SetPosition(20, 12)
        self.lblSelectDung.SetText("1. Zindan Seçimi:")
        self.lblSelectDung.SetFontColor(0.9, 0.8, 0.3)
        self.lblSelectDung.Show()

        self.dungButtons = []
        for i, d in enumerate(DUNGEONS):
            b = ui.Button()
            b.SetParent(self.createPage)
            b.SetPosition(20 + ((i % 4) * 150), 36 + ((i // 4) * 36))
            b.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
            b.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
            b.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
            b.SetText(f"{d['icon']} {d['name']}")
            b.SetEvent(lambda idx=i: self.__SelectDungeon(idx))
            b.Show()
            self.dungButtons.append(b)

        self.lblSelectRole = ui.TextLine()
        self.lblSelectRole.SetParent(self.createPage)
        self.lblSelectRole.SetPosition(20, 125)
        self.lblSelectRole.SetText("2. Aranan Rol:")
        self.lblSelectRole.SetFontColor(0.9, 0.8, 0.3)
        self.lblSelectRole.Show()

        self.roleButtons = []
        for i, r in enumerate(ROLES):
            b = ui.Button()
            b.SetParent(self.createPage)
            b.SetPosition(20 + (i * 150), 148)
            b.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
            b.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
            b.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
            b.SetText(r)
            b.SetEvent(lambda idx=i: self.__SelectRole(idx))
            b.Show()
            self.roleButtons.append(b)

        self.lblNotePrompt = ui.TextLine()
        self.lblNotePrompt.SetParent(self.createPage)
        self.lblNotePrompt.SetPosition(20, 200)
        self.lblNotePrompt.SetText("3. Lobi Başlığı ve Notu:")
        self.lblNotePrompt.SetFontColor(0.9, 0.8, 0.3)
        self.lblNotePrompt.Show()

        self.noteInputBar = ui.Bar()
        self.noteInputBar.SetParent(self.createPage)
        self.noteInputBar.SetPosition(20, 224)
        self.noteInputBar.SetSize(WIDTH - 64, 30)
        self.noteInputBar.SetColor(0xCC0B1017)
        self.noteInputBar.Show()

        self.noteInput = ui.EditLine()
        self.noteInput.SetParent(self.noteInputBar)
        self.noteInput.SetPosition(8, 7)
        self.noteInput.SetSize(WIDTH - 80, 20)
        self.noteInput.SetMax(64)
        self.noteInput.SetText("Hızlı zindan tamamlaması, hazır oyuncular davetlidir.")
        self.noteInput.Show()

        self.btnSubmitLobby = ui.Button()
        self.btnSubmitLobby.SetParent(self.createPage)
        self.btnSubmitLobby.SetPosition(20, 280)
        self.btnSubmitLobby.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnSubmitLobby.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnSubmitLobby.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnSubmitLobby.SetText("Lobiyi Yayınla")
        self.btnSubmitLobby.SetEvent(self.__OnClickSubmitLobby)
        self.btnSubmitLobby.Show()

        # Footer Actions
        self.footer = ui.Bar()
        self.footer.SetParent(self)
        self.footer.SetPosition(12, 436)
        self.footer.SetSize(WIDTH - 24, 36)
        self.footer.SetColor(0x88141C2B)
        self.footer.Show()

        self.btnRefresh = ui.Button()
        self.btnRefresh.SetParent(self.footer)
        self.btnRefresh.SetPosition(10, 5)
        self.btnRefresh.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
        self.btnRefresh.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
        self.btnRefresh.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
        self.btnRefresh.SetText("Yenile")
        self.btnRefresh.SetEvent(self.__RefreshLobbyList)
        self.btnRefresh.Show()

        self.btnDismiss = ui.Button()
        self.btnDismiss.SetParent(self.footer)
        self.btnDismiss.SetPosition(WIDTH - 150, 5)
        self.btnDismiss.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnDismiss.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnDismiss.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnDismiss.SetText("Kapat")
        self.btnDismiss.SetEvent(self.Close)
        self.btnDismiss.Show()

    def Open(self):
        self.__RefreshLobbyList()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def __SwitchTab(self, tabIdx):
        self.selectedTab = tabIdx
        if tabIdx == 0:
            self.browsePage.Show()
            self.createPage.Hide()
            self.__RefreshLobbyList()
        else:
            self.browsePage.Hide()
            self.createPage.Show()

    def __SelectDungeon(self, idx):
        self.selectedDungeonIdx = idx
        chat.AppendChat(chat.CHAT_TYPE_INFO, f"[LFG] Zindan seçildi: {DUNGEONS[idx]['name']}")

    def __SelectRole(self, idx):
        self.selectedRoleIdx = idx
        chat.AppendChat(chat.CHAT_TYPE_INFO, f"[LFG] Aranan rol seçildi: {ROLES[idx]}")

    def __RefreshLobbyList(self):
        for i, row in enumerate(self.lobbyRows):
            if i < len(ACTIVE_LOBBIES):
                l = ACTIVE_LOBBIES[i]
                row["dung"].SetText(l["dungeon_name"])
                row["note"].SetText(l["note"])
                row["host"].SetText(l["host_name"])
                row["lvl"].SetText(f"Lv. {l['min_lvl']}+")
                row["role"].SetText(l["role"])
                row["count"].SetText(f"{l['cur_members']} / {l['max_members']}")
                row["btn"].SetEvent(lambda host=l["host_name"], dung=l["dungeon_name"]: self.__OnClickJoinLobby(host, dung))
                row["box"].Show()
            else:
                row["box"].Hide()

    def __OnClickJoinLobby(self, hostName, dungeonName):
        charName = player.GetName() if hasattr(player, "GetName") else "Karakter"
        if hostName == charName:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[LFG] Kendi lobinize katılamazsınız.")
            return

        chat.AppendChat(chat.CHAT_TYPE_INFO, f"[LFG] {hostName} adlı liderin '{dungeonName}' lobisine katılım isteği iletildi.")
        if self.interface and hasattr(self.interface, "OpenWhisperDialog"):
            self.interface.OpenWhisperDialog(hostName)

    def __OnClickSubmitLobby(self):
        charName = player.GetName() if hasattr(player, "GetName") else "Karakter"
        d = DUNGEONS[self.selectedDungeonIdx]
        role = ROLES[self.selectedRoleIdx]
        note = self.noteInput.GetText().strip() or "Hızlı zindan tamamlaması."

        # Add or update user's lobby in ACTIVE_LOBBIES
        newLobby = {
            "id": len(ACTIVE_LOBBIES) + 1,
            "dungeon_name": d["name"],
            "host_name": charName,
            "min_lvl": d["min_lvl"],
            "role": role,
            "cur_members": 1,
            "max_members": d["max_party"],
            "note": note
        }
        ACTIVE_LOBBIES.insert(0, newLobby)
        chat.AppendChat(chat.CHAT_TYPE_NOTICE, f"[LFG Lobisi] '{d['name']}' için lobi başarıyla oluşturuldu!")
        self.__SwitchTab(0)

    def OnPressEscapeKey(self):
        self.Close()
        return True
