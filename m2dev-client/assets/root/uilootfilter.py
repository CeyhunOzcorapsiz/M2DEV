# -*- coding: utf-8 -*-
# ============================================================================
# M2DEV — Modern Loot Filter Window (Eşya Toplama Filtresi)
# Pure Python 3 & Native Client-Engine Filter (C++20 x64)
# ============================================================================
import ui
import uimodern as uimodern
import player
import chat
import app
import snd
import json
import os
import wndMgr

CONFIG_PATH = "settings/lootfilter.json"

LootFilterBoard = uimodern.SystemBoardClass()

class LootFilterWindow(LootFilterBoard):
    def __init__(self):
        LootFilterBoard.__init__(self)
        self.SetTitleName("Eşya Toplama Filtresi (Loot Filter)")
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetCloseEvent(ui.__mem_func__(self.Close))

        self.cfgEnabled = False
        self.cfgWeapons = False
        self.cfgArmors = False
        self.cfgHelmShield = False
        self.cfgJewelry = False
        self.cfgBooks = False
        self.cfgMaterials = False
        self.cfgStones = False
        self.cfgPotions = False
        self.cfgYang = False
        self.cfgMinRefine = 0 # 0 = All

        self.__BuildUI()
        self.LoadSettings()

    def __del__(self):
        LootFilterBoard.__del__(self)

    def __BuildUI(self):
        WIDTH = 380
        HEIGHT = 390
        self.SetSize(WIDTH, HEIGHT)
        self.SetPosition((wndMgr.GetScreenWidth() - WIDTH) // 2, (wndMgr.GetScreenHeight() - HEIGHT) // 2)

        # Master Toggle Bar
        self.masterBar = ui.Bar()
        self.masterBar.SetParent(self)
        self.masterBar.SetPosition(18, 38)
        self.masterBar.SetSize(344, 40)
        self.masterBar.SetColor(uimodern.PanelColor("panel", 0xC0101C2C))
        self.masterBar.Show()

        self.btnMaster = ui.Button()
        self.btnMaster.SetParent(self.masterBar)
        self.btnMaster.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_Button_01.sub"))
        self.btnMaster.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_Button_02.sub"))
        self.btnMaster.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_Button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnMaster, "d:/ymir work/ui/public/large_Button_03.sub")
        self.btnMaster.SetPosition(10, 8)
        self.btnMaster.SetText("Filtre: KAPALI")
        self.btnMaster.SetEvent(ui.__mem_func__(self.__ToggleMaster))
        self.btnMaster.Show()

        self.txtMasterDesc = ui.TextLine()
        self.txtMasterDesc.SetParent(self.masterBar)
        self.txtMasterDesc.SetPosition(120, 13)
        self.txtMasterDesc.SetFontColor(0.7, 0.8, 0.9)
        self.txtMasterDesc.SetText("(Işaretli kategoriler toplanmaz)")
        self.txtMasterDesc.Show()

        # Categories Container
        self.catBar = ui.Bar()
        self.catBar.SetParent(self)
        self.catBar.SetPosition(18, 86)
        self.catBar.SetSize(344, 195)
        self.catBar.SetColor(uimodern.PanelColor("panel", 0x900E1622))
        self.catBar.Show()

        # Checkbox definitions: (key, label, x, y)
        items = [
            ("weapons", "Silahlari Filtrele", 16, 12),
            ("armors", "Zirhlari Filtrele", 180, 12),
            ("helm_shield", "Kask ve Kalkanlari Filtrele", 16, 42),
            ("jewelry", "Takilari Filtrele (Kolye/Kupe)", 180, 42),
            ("books", "Beceri Kitaplarini Filtrele", 16, 72),
            ("materials", "Arti Basma / Malzemeleri Filtrele", 180, 72),
            ("stones", "Tashlari Filtrele (+0 .. +4)", 16, 102),
            ("potions", "Iksirleri Filtrele", 180, 102),
            ("yang", "Yere Dusen Yanglari Filtrele", 16, 132),
        ]

        self.checkboxes = {}
        for key, label, x, y in items:
            box = ui.Bar()
            box.SetParent(self.catBar)
            box.SetPosition(x, y)
            box.SetSize(18, 18)
            box.SetColor(0xD0182436)
            box.Show()

            checkMark = ui.TextLine()
            checkMark.SetParent(box)
            checkMark.SetPosition(4, 2)
            checkMark.SetFontColor(0.2, 1.0, 0.4)
            checkMark.SetText("")
            checkMark.Show()

            txt = ui.TextLine()
            txt.SetParent(self.catBar)
            txt.SetPosition(x + 24, y + 2)
            txt.SetFontColor(0.85, 0.85, 0.85)
            uimodern.SetBoundedLabel(txt, label, 128)
            txt.Show()

            btnClick = ui.Button()
            btnClick.SetParent(self.catBar)
            btnClick.SetPosition(x, y)
            btnClick.SetSize(140, 20)
            if uimodern.ENABLED:
                btnClick._modernTextButton = True
                btnClick.SetToolTipText(label)
            btnClick.SetEvent(ui.__mem_func__(self.__MakeToggleCheckFunc(key)))
            btnClick.Show()

            self.checkboxes[key] = {
                "box": box,
                "mark": checkMark,
                "txt": txt,
                "btn": btnClick,
                "checked": False
            }

        # Min Refine Level Bar
        self.refineBar = ui.Bar()
        self.refineBar.SetParent(self)
        self.refineBar.SetPosition(18, 288)
        self.refineBar.SetSize(344, 45)
        self.refineBar.SetColor(uimodern.PanelColor("panel", 0x900E1622))
        self.refineBar.Show()

        lblRefine = ui.TextLine()
        lblRefine.SetParent(self.refineBar)
        lblRefine.SetPosition(12, 14)
        lblRefine.SetFontColor(1.0, 0.85, 0.4)
        lblRefine.SetText("Ekipman Min. Seviye:")
        lblRefine.Show()

        self.refineButtons = []
        options = [(0, "Tumu"), (4, "+4+"), (7, "+7+"), (9, "+9")]
        for idx, (val, text) in enumerate(options):
            b = ui.Button()
            b.SetParent(self.refineBar)
            b.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_Button_01.sub"))
            b.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_Button_02.sub"))
            b.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_Button_03.sub"))
            uimodern.SetSystemDisabledVisual(b, "d:/ymir work/ui/public/small_Button_03.sub")
            b.SetPosition(135 + idx * 48, 10)
            b.SetText(text)
            b.SetEvent(ui.__mem_func__(self.__MakeSelectRefineFunc(val)))
            b.Show()
            self.refineButtons.append((val, b))

        # Save & Apply Button
        self.btnSave = ui.Button()
        self.btnSave.SetParent(self)
        self.btnSave.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_Button_01.sub"))
        self.btnSave.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_Button_02.sub"))
        self.btnSave.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_Button_03.sub"))
        uimodern.SetSystemDisabledVisual(self.btnSave, "d:/ymir work/ui/public/large_Button_03.sub")
        self.btnSave.SetPosition(146, 342)
        self.btnSave.SetText("Kaydet & Uygula")
        self.btnSave.SetEvent(ui.__mem_func__(self.SaveSettings))
        self.btnSave.Show()

    def __ToggleMaster(self):
        self.cfgEnabled = not self.cfgEnabled
        self.__RefreshMasterVisual()
        self.ApplyToEngine()
        snd.PlaySound("sound/ui/button_click.wav")

    def __RefreshMasterVisual(self):
        if self.cfgEnabled:
            self.btnMaster.SetText("Filtre: ACIK")
            self.btnMaster.Down()
        else:
            self.btnMaster.SetText("Filtre: KAPALI")
            self.btnMaster.SetUp()

    def __MakeToggleCheckFunc(self, key):
        return lambda: self.ToggleCheck(key)

    def ToggleCheck(self, key):
        cb = self.checkboxes[key]
        cb["checked"] = not cb["checked"]
        cb["mark"].SetText("V" if cb["checked"] else "")
        self.ApplyToEngine()
        snd.PlaySound("sound/ui/click.wav")

    def __MakeSelectRefineFunc(self, val):
        return lambda: self.SelectRefine(val)

    def SelectRefine(self, val):
        self.cfgMinRefine = val
        for rVal, btn in self.refineButtons:
            if rVal == val:
                btn.Down()
            else:
                btn.SetUp()
        self.ApplyToEngine()
        snd.PlaySound("sound/ui/click.wav")

    def ApplyToEngine(self):
        try:
            player.SetLootFilterConfig(
                1 if self.cfgEnabled else 0,
                1 if self.checkboxes["weapons"]["checked"] else 0,
                1 if self.checkboxes["armors"]["checked"] else 0,
                1 if self.checkboxes["helm_shield"]["checked"] else 0,
                1 if self.checkboxes["jewelry"]["checked"] else 0,
                1 if self.checkboxes["books"]["checked"] else 0,
                1 if self.checkboxes["materials"]["checked"] else 0,
                1 if self.checkboxes["stones"]["checked"] else 0,
                1 if self.checkboxes["potions"]["checked"] else 0,
                1 if self.checkboxes["yang"]["checked"] else 0,
                self.cfgMinRefine
            )
        except Exception as e:
            pass

    def SaveSettings(self):
        self.ApplyToEngine()
        data = {
            "enabled": self.cfgEnabled,
            "weapons": self.checkboxes["weapons"]["checked"],
            "armors": self.checkboxes["armors"]["checked"],
            "helm_shield": self.checkboxes["helm_shield"]["checked"],
            "jewelry": self.checkboxes["jewelry"]["checked"],
            "books": self.checkboxes["books"]["checked"],
            "materials": self.checkboxes["materials"]["checked"],
            "stones": self.checkboxes["stones"]["checked"],
            "potions": self.checkboxes["potions"]["checked"],
            "yang": self.checkboxes["yang"]["checked"],
            "min_refine": self.cfgMinRefine
        }
        try:
            if not os.path.exists("settings"):
                os.makedirs("settings")
            with open(CONFIG_PATH, "w") as f:
                json.dump(data, f, indent=4)
            chat.AppendChat(chat.CHAT_TYPE_INFO, "Esya toplama filtresi ayarlari kaydedildi.")
            snd.PlaySound("sound/ui/money.wav")
        except Exception as e:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "Ayarlar kaydedilemedi: " + str(e))

    def LoadSettings(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r") as f:
                    data = json.load(f)
                self.cfgEnabled = data.get("enabled", False)
                for key in self.checkboxes:
                    checked = data.get(key, False)
                    self.checkboxes[key]["checked"] = checked
                    self.checkboxes[key]["mark"].SetText("V" if checked else "")
                self.cfgMinRefine = data.get("min_refine", 0)
                self.__RefreshMasterVisual()
                self.SelectRefine(self.cfgMinRefine)
                self.ApplyToEngine()
                return
            except:
                pass

        self.__RefreshMasterVisual()
        self.SelectRefine(0)
        self.ApplyToEngine()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True
