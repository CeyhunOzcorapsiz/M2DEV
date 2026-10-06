import os
import shutil
import re

ROOT_DIR = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client\assets\root"
CEWO_DIR = r"c:\Users\Ceyhun\Desktop\M2DEV\Celestial_extracted\cewo"

def step1_integrate_switchbot():
    src = os.path.join(CEWO_DIR, "cw_switchbot.py")
    dst = os.path.join(ROOT_DIR, "cw_switchbot.py")
    print(f"[*] Copying {src} -> {dst}")
    with open(src, "r", encoding="latin-1") as f:
        content = f.read()

    # Prepend coding header
    if not content.startswith("# -*- coding:"):
        content = "# -*- coding: latin-1 -*-\n" + content

    # Ensure Hide alias exists
    if "def Hide(self):" not in content:
        content = content.replace("def _Hide(self):", "def Hide(self):\n\t\tself._Hide()\n\tdef _Hide(self):")

    with open(dst, "w", encoding="latin-1") as f:
        f.write(content)
    print("[+] cw_switchbot.py integrated.")

def step2_integrate_lootfilter():
    src = os.path.join(CEWO_DIR, "cw_lootfilter.py")
    dst = os.path.join(ROOT_DIR, "cw_lootfilter.py")
    print(f"[*] Copying {src} -> {dst}")
    with open(src, "r", encoding="latin-1") as f:
        content = f.read()

    # Prepend coding header
    if not content.startswith("# -*- coding:"):
        content = "# -*- coding: latin-1 -*-\n" + content

    # Replace AppData path with portable config path
    content = content.replace('"%s\\Celestial World\\config\\\\pa_filter.json" % (os.getenv(\'APPDATA\'))', '"config/pa_filter.json"')
    content = content.replace("'%s\\Celestial World\\config\\\\pa_filter.json' % (os.getenv('APPDATA'))", '"config/pa_filter.json"')
    content = content.replace('"%s\\Celestial World\\config\\\\pa_filter.json" % (os.getenv(\'APPDATA\'))', '"config/pa_filter.json"')

    # Safe uiToolTip import
    content = content.replace("import uiToolTip", "try:\n\timport uiToolTip\nexcept:\n\timport uitooltip as uiToolTip")

    with open(dst, "w", encoding="latin-1") as f:
        f.write(content)
    print("[+] cw_lootfilter.py integrated.")

def step3_integrate_paragon():
    src = os.path.join(CEWO_DIR, "uiparagon.py")
    dst = os.path.join(ROOT_DIR, "uiparagon.py")
    print(f"[*] Copying {src} -> {dst}")
    with open(src, "r", encoding="latin-1") as f:
        content = f.read()

    # Prepend coding header
    if not content.startswith("# -*- coding:"):
        content = "# -*- coding: latin-1 -*-\n" + content

    # Safe uiToolTip import
    content = content.replace("import uiToolTip", "try:\n\timport uiToolTip\nexcept:\n\timport uitooltip as uiToolTip")

    with open(dst, "w", encoding="latin-1") as f:
        f.write(content)
    print("[+] uiparagon.py integrated.")

def step4_update_uiscriptlocale():
    path = os.path.join(ROOT_DIR, "uiscriptlocale.py")
    with open(path, "r", encoding="latin-1") as f:
        content = f.read()

    defs = """
# Paragon & QoL definitions
BUILD_LIST_TITLE = "Paragon Builds"
BUILD_LIST_BUTTON_LOAD = "Load"
BUILD_LIST_BUTTON_DELETE = "Delete"
BUILD_LIST_BUTTON_SAVE = "Save"
"""
    if "BUILD_LIST_TITLE" not in content:
        content += defs
        with open(path, "w", encoding="latin-1") as f:
            f.write(content)
        print("[+] uiscriptlocale.py updated.")

def step5_update_localeinfo():
    path = os.path.join(ROOT_DIR, "localeinfo.py")
    with open(path, "r", encoding="latin-1") as f:
        content = f.read()

    defs = """
# Paragon & Celestial Tooltip lambdas and constants
TOOLTIP_CON = lambda x: "Vitality +%d" % x
TOOLTIP_INT = lambda x: "Intelligence +%d" % x
TOOLTIP_STR = lambda x: "Strength +%d" % x
TOOLTIP_DEX = lambda x: "Dexterity +%d" % x
MOUNT_SYSTEM_ATTR2 = "Attack Value"
TOOLTIP_MAGIC_POWER = lambda x: "Magic Attack +%d" % x
TOOLTIP_APPLY_CRITICAL_PCT = lambda x: "Critical Chance +%d%%" % x
ATTR_BOARD_PENETRATE_PCT = "Penetration Chance"
TOOLTIP_DEF_GRADE = lambda x: "Defense +%d" % x
TOOLTIP_MAX_HP = lambda x: "Max HP +%d" % x
TOOLTIP_RESIST_MONSTER = lambda x: "Monster Resistance +%d%%" % x
TOOLTIP_HP_REGEN = lambda x: "HP Regeneration +%d%%" % x
ATTR_BOARD_LIGHT_SPEED = "Movement Speed"
MOUNT_EXP_BONUS = "EXP Bonus"
GOLD_BONUS = "Yang Bonus"
ITEM_BONUS = "Item Drop Bonus"

STAT_TOOLTIP_CON = "Increases HP and Defense"
STAT_TOOLTIP_INT = "Increases SP and Magic"
STAT_TOOLTIP_STR = "Increases Attack Value"
STAT_TOOLTIP_DEX = "Increases Evasion and Damage"
STAT_TOOLTIP_AW = "Increases Attack Power"
STAT_TOOLTIP_MK = "Increases Magic Attack"
STAT_TOOLTIP_CRIT = "Increases Critical Chance"
STAT_TOOLTIP_DB = "Increases Penetration Chance"
STAT_TOOLTIP_DEF = "Increases Defense"
STAT_TOOLTIP_TP = "Increases Max Health"
"""
    if "TOOLTIP_CON" not in content:
        content += defs
        with open(path, "w", encoding="latin-1") as f:
            f.write(content)
        print("[+] localeinfo.py updated.")

def step6_update_constinfo():
    path = os.path.join(ROOT_DIR, "constinfo.py")
    with open(path, "r", encoding="latin-1") as f:
        content = f.read()

    defs = """
SWITCHER_VNUM = 71084
SWITCHER_RARE_VNUM = 71052
"""
    if "SWITCHER_VNUM" not in content:
        content += defs
        with open(path, "w", encoding="latin-1") as f:
            f.write(content)
        print("[+] constinfo.py updated.")

def step7_update_game_py():
    path = os.path.join(ROOT_DIR, "game.py")
    with open(path, "r", encoding="latin-1") as f:
        content = f.read()

    hook = """\t\tonPressKeyDict[app.DIK_F4]\t= lambda: self.__PressQuickSlot(7)
\t\tonPressKeyDict[app.DIK_F5]\t= lambda: self.interface.ToggleSwitchbot()
\t\tonPressKeyDict[app.DIK_F6]\t= lambda: self.interface.ToggleLootFilter()
\t\tonPressKeyDict[app.DIK_F7]\t= lambda: self.interface.ToggleParagonWindow()
\t\tonPressKeyDict[app.DIK_X]\t= lambda: self.interface.ToggleParagonWindow()"""

    if "ToggleSwitchbot" not in content:
        content = content.replace("\t\tonPressKeyDict[app.DIK_F4]\t= lambda: self.__PressQuickSlot(7)", hook)
        with open(path, "w", encoding="latin-1") as f:
            f.write(content)
        print("[+] game.py updated with F5/F6/F7/X hotkeys.")

def step8_update_interfacemodule():
    path = os.path.join(ROOT_DIR, "interfacemodule.py")
    with open(path, "r", encoding="latin-1") as f:
        content = f.read()

    init_hook = """\t\tsystemSetting.SetInterfaceHandler(self)
\t\tself.wndSwitchbot = None
\t\tself.wndLootFilter = None
\t\tself.wndParagon = None"""

    methods_hook = """
\tdef ToggleSwitchbot(self):
\t\tif not self.wndSwitchbot:
\t\t\ttry:
\t\t\t\timport cw_switchbot
\t\t\t\tself.wndSwitchbot = cw_switchbot.Bot()
\t\t\texcept Exception as e:
\t\t\t\tchat.AppendChat(chat.CHAT_TYPE_INFO, "[Switchbot Error] " + str(e))
\t\t\t\treturn
\t\tif self.wndSwitchbot.IsShow():
\t\t\tself.wndSwitchbot.Hide()
\t\telse:
\t\t\tself.wndSwitchbot.Show()

\tdef ToggleLootFilter(self):
\t\tif not self.wndLootFilter:
\t\t\ttry:
\t\t\t\timport cw_lootfilter
\t\t\t\tself.wndLootFilter = cw_lootfilter.LootFilterWindow()
\t\t\texcept Exception as e:
\t\t\t\tchat.AppendChat(chat.CHAT_TYPE_INFO, "[LootFilter Error] " + str(e))
\t\t\t\treturn
\t\tif self.wndLootFilter.IsShow():
\t\t\tself.wndLootFilter.Close()
\t\telse:
\t\t\tself.wndLootFilter.Show()

\tdef ToggleParagonWindow(self, state="BASE"):
\t\tif not self.wndParagon:
\t\t\ttry:
\t\t\t\timport uiparagon
\t\t\t\tself.wndParagon = uiparagon.ParagonWindow()
\t\t\texcept Exception as e:
\t\t\t\tchat.AppendChat(chat.CHAT_TYPE_INFO, "[Paragon Error] " + str(e))
\t\t\t\treturn
\t\tif self.wndParagon.IsShow():
\t\t\tself.wndParagon.Close()
\t\telse:
\t\t\tself.wndParagon.Show()
"""

    if "ToggleSwitchbot" not in content:
        content = content.replace("\t\tsystemSetting.SetInterfaceHandler(self)", init_hook)
        content += methods_hook
        with open(path, "w", encoding="latin-1") as f:
            f.write(content)
        print("[+] interfacemodule.py updated with QoL methods.")

if __name__ == "__main__":
    step1_integrate_switchbot()
    step2_integrate_lootfilter()
    step3_integrate_paragon()
    step4_update_uiscriptlocale()
    step5_update_localeinfo()
    step6_update_constinfo()
    step7_update_game_py()
    step8_update_interfacemodule()
    print("[*] All QoL systems integrated successfully!")
