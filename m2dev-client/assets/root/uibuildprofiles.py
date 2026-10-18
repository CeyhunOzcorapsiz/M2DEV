# -*- coding: utf-8 -*-
"""
M2DEV — Karakter Build Profilleri ve Hızlı Set Değişimi (D3.1)
3 farklı ekipman + mühür setini kaydetme, tek tıkla güvenli kuşanma ve savaş kilidi kontrolü.
"""
import os
import json
import app
import ui
import net
import player
import chrmgr
import chat
import snd
import uimodern

PROFILES_CONFIG_FILE = "config/build_profiles.json"
NUM_PROFILES = 3


class BuildProfilesWindow(ui.BoardWithTitleBar):
    WIDTH = 520
    HEIGHT = 440

    def __init__(self, interface=None):
        ui.BoardWithTitleBar.__init__(self)
        self.interface = interface
        self.language = "en" if app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en") else "tr"
        self.selectedProfile = 0
        self.profilesData = self._LoadProfiles()
        self.children = []
        self.profileTabButtons = []
        self.slotIcons = []

        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName(self.Text("Build Profilleri & Hızlı Set Değişimi", "Build Profiles & Quick Swap"))
        self.SetCloseEvent(self.Close)

        self._BuildUI()
        self._RefreshUI()
        self.Hide()

    def Text(self, tr, en):
        return tr if self.language == "tr" else en

    def _LoadProfiles(self):
        defaultProfiles = [
            {"name": "Profil 1: Farm / PvE", "items": [], "seal_preset": 0},
            {"name": "Profil 2: Boss / Metin", "items": [], "seal_preset": 1},
            {"name": "Profil 3: Zindan / Savunma", "items": [], "seal_preset": 2},
        ]
        if not os.path.exists("config"):
            try:
                os.makedirs("config")
            except Exception:
                pass

        if os.path.exists(PROFILES_CONFIG_FILE):
            try:
                with open(PROFILES_CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and len(data) >= NUM_PROFILES:
                        return data[:NUM_PROFILES]
            except Exception:
                pass
        return defaultProfiles

    def _SaveProfiles(self):
        try:
            with open(PROFILES_CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.profilesData, f, indent=2, ensure_ascii=False)
        except Exception as e:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Build Profile Error] " + str(e))

    def _BuildUI(self):
        # 1. Profile Tabs (3 Large Horizontal Buttons)
        tabX = 20
        tabY = 38
        for i in range(NUM_PROFILES):
            btn = uimodern.CreateButton("secondary", "tab")
            btn.SetParent(self)
            btn.SetPosition(tabX, tabY)
            btn.SetText(f"Profil {i + 1}")
            btn.SetEvent(lambda idx=i: self._SelectProfile(idx))
            btn.Show()
            self.profileTabButtons.append(btn)
            self.children.append(btn)
            tabX += 160

        # 2. Main Profile Content Panel
        mainBox = ui.Bar()
        mainBox.SetParent(self)
        mainBox.SetPosition(20, 78)
        mainBox.SetSize(480, 290)
        mainBox.SetColor(0xFF141A23)
        mainBox.Show()
        self.children.append(mainBox)
        self.mainBox = mainBox

        # Profile Name Header & Edit
        self.nameLabel = ui.TextLine()
        self.nameLabel.SetParent(mainBox)
        self.nameLabel.SetPosition(16, 14)
        self.nameLabel.SetText("Profil Adı:")
        self.nameLabel.SetPackedFontColor(0xFFD2B46E)
        self.nameLabel.Show()
        self.children.append(self.nameLabel)

        nameEditBox = ui.Bar()
        nameEditBox.SetParent(mainBox)
        nameEditBox.SetPosition(16, 36)
        nameEditBox.SetSize(280, 24)
        nameEditBox.SetColor(0xFF1E2634)
        nameEditBox.Show()
        self.children.append(nameEditBox)

        self.nameEdit = ui.EditLine()
        self.nameEdit.SetParent(nameEditBox)
        self.nameEdit.SetPosition(6, 4)
        self.nameEdit.SetSize(268, 18)
        self.nameEdit.SetMax(32)
        self.nameEdit.SetText("")
        self.nameEdit.SetReturnEvent(self._OnRenameProfile)
        self.nameEdit.Show()
        self.children.append(self.nameEdit)

        renameBtn = uimodern.CreateButton("secondary", "compact")
        renameBtn.SetParent(mainBox)
        renameBtn.SetPosition(304, 36)
        renameBtn.SetText(self.Text("Adı Kaydet", "Rename"))
        renameBtn.SetEvent(self._OnRenameProfile)
        renameBtn.Show()
        self.children.append(renameBtn)

        # Status & Info
        self.infoLabel = ui.TextLine()
        self.infoLabel.SetParent(mainBox)
        self.infoLabel.SetPosition(16, 72)
        self.infoLabel.SetText(self.Text("Kayıtlı Ekipman Parçaları: 0 parça", "Saved Equipment: 0 items"))
        self.infoLabel.SetPackedFontColor(0xFF94A3B8)
        self.infoLabel.Show()
        self.children.append(self.infoLabel)

        # Items Preview Grid
        previewBox = ui.Bar()
        previewBox.SetParent(mainBox)
        previewBox.SetPosition(16, 96)
        previewBox.SetSize(448, 130)
        previewBox.SetColor(0xFF0F131A)
        previewBox.Show()
        self.children.append(previewBox)
        self.previewBox = previewBox

        # Action Buttons inside mainBox
        saveBtn = uimodern.CreateButton("secondary", "large")
        saveBtn.SetParent(mainBox)
        saveBtn.SetPosition(16, 238)
        saveBtn.SetText(self.Text("Mevcut Seti Kaydet", "Save Current Build"))
        saveBtn.SetEvent(self._OnSaveCurrentBuild)
        saveBtn.Show()
        self.children.append(saveBtn)

        equipBtn = uimodern.CreateButton("primary", "large")
        equipBtn.SetParent(mainBox)
        equipBtn.SetPosition(260, 238)
        equipBtn.SetText(self.Text("Profili Kuşan (1-Tık)", "Equip Profile (1-Click)"))
        equipBtn.SetEvent(self._OnEquipProfile)
        equipBtn.Show()
        self.children.append(equipBtn)

        # 3. Bottom Notice (Combat Lock Rules)
        notice = ui.TextLine()
        notice.SetParent(self)
        notice.SetPosition(20, 380)
        notice.SetText(self.Text("ℹ Savaş Kilidi: Son 3 saniye içinde hasar aldıysanız/verdiyseniz profil değiştirilemez.", "ℹ Combat Lock: Profile cannot be swapped within 3 seconds of taking/dealing damage."))
        notice.SetPackedFontColor(0xFF649FD9)
        notice.Show()
        self.children.append(notice)

    def _SelectProfile(self, index):
        self.selectedProfile = index
        self._RefreshUI()

    def _RefreshUI(self):
        for idx, btn in enumerate(self.profileTabButtons):
            btn.SetSelected(idx == self.selectedProfile)

        curProfile = self.profilesData[self.selectedProfile]
        self.nameEdit.SetText(curProfile.get("name", f"Profil {self.selectedProfile + 1}"))
        items = curProfile.get("items", [])
        self.infoLabel.SetText(self.Text(f"Kayıtlı Ekipman Parçaları: {len(items)} parça (Mühür Seti: {self.selectedProfile + 1})", f"Saved Items: {len(items)} pieces (Seal Preset: {self.selectedProfile + 1})"))

        # Render preview items
        for widget in self.slotIcons:
            widget.Hide()
        self.slotIcons = []

        if not items:
            emptyLabel = ui.TextLine()
            emptyLabel.SetParent(self.previewBox)
            emptyLabel.SetPosition(130, 55)
            emptyLabel.SetText(self.Text("Henüz kaydedilmiş ekipman yok.", "No equipment saved yet."))
            emptyLabel.SetPackedFontColor(0xFF64748B)
            emptyLabel.Show()
            self.slotIcons.append(emptyLabel)
            return

        iconX = 12
        iconY = 12
        import item
        for entry in items:
            vnum = entry.get("vnum", 0)
            if vnum <= 0:
                continue
            item.SelectItem(vnum)
            itemName = item.GetItemName()

            itemBadge = ui.Bar()
            itemBadge.SetParent(self.previewBox)
            itemBadge.SetPosition(iconX, iconY)
            itemBadge.SetSize(136, 24)
            itemBadge.SetColor(0xFF1E293B)
            itemBadge.Show()
            self.slotIcons.append(itemBadge)

            txt = ui.TextLine()
            txt.SetParent(itemBadge)
            txt.SetPosition(6, 4)
            shortName = itemName if len(itemName) <= 15 else (itemName[:14] + "..")
            txt.SetText(shortName)
            txt.SetPackedFontColor(0xFFF1F5F9)
            txt.Show()
            self.slotIcons.append(txt)

            iconX += 144
            if iconX > 300:
                iconX = 12
                iconY += 28

    def _OnRenameProfile(self):
        newName = self.nameEdit.GetText().strip()
        if newName:
            self.profilesData[self.selectedProfile]["name"] = newName
            self._SaveProfiles()
            snd.PlaySound("sound/ui/click.wav")
            chat.AppendChat(chat.CHAT_TYPE_INFO, self.Text(f"[Build] Profil adı güncellendi: {newName}", f"[Build] Profile renamed to: {newName}"))

    @staticmethod
    def _Signature(cell):
        """vnum + bonus lines + sockets: two copies of one item type are different items."""
        vnum = player.GetItemIndex(cell)
        attrs = [list(player.GetItemAttribute(cell, i)) for i in range(player.ATTRIBUTE_SLOT_MAX_NUM)]
        sockets = [player.GetItemMetinSocket(cell, i) for i in range(player.METIN_SOCKET_MAX_NUM)]
        return {"vnum": vnum, "attrs": attrs, "sockets": sockets}

    @staticmethod
    def _Same(cell, entry):
        if player.GetItemIndex(cell) != entry.get("vnum", 0):
            return False
        # Profiles saved before signatures existed only know the vnum.
        if "attrs" not in entry:
            return True
        current = BuildProfilesWindow._Signature(cell)
        return current["attrs"] == entry.get("attrs") and current["sockets"] == entry.get("sockets")

    def _OnSaveCurrentBuild(self):
        savedItems = []
        # Record standard equipment slots
        for i in range(player.EQUIPMENT_PAGE_COUNT):
            slotNumber = player.EQUIPMENT_SLOT_START + i
            if player.GetItemIndex(slotNumber) > 0:
                entry = self._Signature(slotNumber)
                entry["slot"] = slotNumber
                savedItems.append(entry)

        if app.ENABLE_NEW_EQUIPMENT_SYSTEM:
            for i in range(player.NEW_EQUIPMENT_SLOT_COUNT):
                slotNumber = player.NEW_EQUIPMENT_SLOT_START + i
                if player.GetItemIndex(slotNumber) > 0:
                    entry = self._Signature(slotNumber)
                    entry["slot"] = slotNumber
                    savedItems.append(entry)

        self.profilesData[self.selectedProfile]["items"] = savedItems
        self._SaveProfiles()

        snd.PlaySound("sound/ui/loginbutton.wav")
        chat.AppendChat(chat.CHAT_TYPE_INFO, self.Text(f"[Build] {len(savedItems)} ekipman parçası başarıyla kaydedildi!", f"[Build] {len(savedItems)} equipment items successfully saved!"))
        self._RefreshUI()

    def _OnEquipProfile(self):
        # 1. Combat safety lock: if character dealt or took damage within last 3 seconds
        if hasattr(chrmgr, "GetCombatSecondsSinceLastAction"):
            sec = chrmgr.GetCombatSecondsSinceLastAction()
            if sec < 3.0:
                snd.PlaySound("sound/ui/loginfailure.wav")
                chat.AppendChat(chat.CHAT_TYPE_INFO, self.Text(f"Savaş halindeyken profil değiştirilemez! ({3.0 - sec:.1f} sn bekleyin)", f"Cannot swap profiles during combat! (Wait {3.0 - sec:.1f}s)"))
                return

        curProfile = self.profilesData[self.selectedProfile]
        itemsToEquip = curProfile.get("items", [])
        if not itemsToEquip:
            chat.AppendChat(chat.CHAT_TYPE_INFO, self.Text("Bu profilde kayıtlı eşya bulunmuyor.", "No items saved in this profile."))
            return

        swappedCount = 0
        totalInvCells = player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT

        for entry in itemsToEquip:
            targetVnum = entry.get("vnum", 0)
            targetSlot = entry.get("slot", 0)
            if targetVnum <= 0:
                continue

            # If already wearing this exact item in targetSlot, continue
            if self._Same(targetSlot, entry):
                continue

            # Find this exact item (same bonuses and sockets) in the inventory
            foundCell = -1
            for cell in range(totalInvCells):
                if self._Same(cell, entry):
                    foundCell = cell
                    break

            if foundCell >= 0:
                net.SendItemUsePacket(foundCell)
                swappedCount += 1

        # Seal loadouts are applied from the Seal Vault; a profile never swaps seals on its own.

        snd.PlaySound("sound/ui/drop.wav")
        profileName = curProfile.get("name", f"Profil {self.selectedProfile + 1}")
        chat.AppendChat(chat.CHAT_TYPE_INFO, self.Text(f"[Build] {profileName} başarıyla kuşandı ({swappedCount} parça değiştirildi).", f"[Build] {profileName} equipped ({swappedCount} items swapped)."))

    def Open(self):
        self._RefreshUI()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True
