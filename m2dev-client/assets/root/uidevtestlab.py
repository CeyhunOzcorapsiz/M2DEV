"""GM Geliştirme ve Test Alanı (Dev Test Lab - U02).

ENABLE_DEV_TEST_LAB istemci kontrol paneli:
İstasyonlar (Kukla, Mob Grubu, Metin, Boss, VFX), Test Kitleri,
3 Aşamalı Mini Zindan ve Gerçek Zamanlı DPS / Hasar Göstergesi.
"""
import ui
import uimodern
import wndMgr
import net
import chat

# DevTestLab Actions & Stations (common/dev_test_lab.h)
ACTION_ENTER = 1
ACTION_EXIT = 2
ACTION_SPAWN_STATION = 3
ACTION_RESET = 4
ACTION_LOAD_KIT = 5
ACTION_DUNGEON_START = 6
ACTION_DUNGEON_RESET = 7

STATION_NONE = 0
STATION_DUMMY = 1
STATION_MOB_PACK = 2
STATION_METIN = 3
STATION_BOSS = 4
STATION_VFX = 5

ARMOR_LOW = 0
ARMOR_MID = 1
ARMOR_HIGH = 2

KIT_PLUS_0 = 0
KIT_PLUS_5 = 1

DUNGEON_IDLE = 0
DUNGEON_STAGE1 = 1
DUNGEON_STAGE2 = 2
DUNGEON_STAGE3 = 3
DUNGEON_COMPLETED = 4

class DevTestLabWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width = 460
        self._height = 420
        self.SetSize(self._width, self._height)
        self.SetTitleName("GM Test Laboratuvarı (Dev Lab)")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(
            max(0, (wndMgr.GetScreenWidth() - self._width) // 2),
            max(0, (wndMgr.GetScreenHeight() - self._height) // 2)
        )
        self._children = []
        self._buttons = []
        self.sequence = 0
        self.in_lab = 0
        self.active_station = 0
        self.dungeon_stage = 0
        self.dps = 0
        self.total_damage = 0
        self.last_hit = 0
        self.hit_count = 0

        # Title / Lab Status
        self.lbl_status = self._text(20, 36, "Durum: Test Alanı Dışında")

        # Section: Lab Control
        self.btn_enter = self._button(20, 60, "Alana Giriş Yap", self.OnEnter, "middle")
        self.btn_exit = self._button(140, 60, "Güvenli Çıkış", self.OnExit, "middle")
        self.btn_reset = self._button(260, 60, "Alanı Sıfırla", self.OnReset, "middle")

        # Section: Stations
        self.lbl_stations = self._text(20, 100, "--- Test İstasyonları ---")
        self.btn_dummy_low = self._button(20, 122, "Kukla (Düşük Zırh)", lambda: self.OnSpawnStation(STATION_DUMMY, ARMOR_LOW), "middle")
        self.btn_dummy_mid = self._button(160, 122, "Kukla (Orta Zırh)", lambda: self.OnSpawnStation(STATION_DUMMY, ARMOR_MID), "middle")
        self.btn_dummy_high = self._button(300, 122, "Kukla (Yüksek Zırh)", lambda: self.OnSpawnStation(STATION_DUMMY, ARMOR_HIGH), "middle")

        self.btn_mob_pack = self._button(20, 156, "Mob Grubu (5x AoE)", lambda: self.OnSpawnStation(STATION_MOB_PACK, 0), "middle")
        self.btn_metin = self._button(160, 156, "Metin Taşı (8017)", lambda: self.OnSpawnStation(STATION_METIN, 0), "middle")
        self.btn_boss = self._button(300, 156, "Boss (Ape Leader)", lambda: self.OnSpawnStation(STATION_BOSS, 0), "middle")
        self.btn_vfx = self._button(20, 190, "VFX / Parçacık Köşesi", lambda: self.OnSpawnStation(STATION_VFX, 0), "middle")

        # Section: Test Kits
        self.lbl_kits = self._text(20, 226, "--- Test Ekipman Kitleri ---")
        self.btn_kit_0 = self._button(20, 248, "Mühür Kiti (+0)", lambda: self.OnLoadKit(KIT_PLUS_0), "middle")
        self.btn_kit_5 = self._button(160, 248, "Mühür Kiti (+5)", lambda: self.OnLoadKit(KIT_PLUS_5), "middle")

        # Section: Mini Dungeon
        self.lbl_dungeon = self._text(20, 282, "--- 3 Aşamalı Test Zindanı ---")
        self.btn_dungeon_start = self._button(20, 304, "Zindanı Başlat", self.OnDungeonStart, "middle")
        self.btn_dungeon_reset = self._button(160, 304, "Zindanı Sıfırla", self.OnDungeonReset, "middle")
        self.lbl_dungeon_state = self._text(300, 310, "Aşama: Beklemede")

        # Section: DPS & Combat Stats
        self.lbl_stats_header = self._text(20, 344, "--- Hasar & DPS Ölçümü ---")
        self.lbl_dps = self._text(20, 366, "DPS: 0  |  Son Vuruş: 0")
        self.lbl_total = self._text(20, 386, "Toplam Hasar: 0  |  İsabet: 0")

        self.Hide()

    def _text(self, x, y, caption):
        label = ui.TextLine()
        label.SetParent(self)
        label.SetPosition(x, y)
        label.SetText(caption)
        label.AddFlag("not_pick")
        label.Show()
        self._children.append(label)
        return label

    def _button(self, x, y, caption, event, size="middle"):
        btn = uimodern.CreateButton(role="secondary", size=size)
        btn.SetParent(self)
        btn.SetPosition(x, y)
        btn.SetText(caption)
        btn.SetEvent(event)
        btn.Show()
        self._buttons.append(btn)
        return btn

    def _send(self, action, station=0, param=0):
        self.sequence = (self.sequence + 1) & 0x7FFFFFFF
        if not hasattr(net, "SendDevTestLab"):
            chat.AppendChat(chat.CHAT_TYPE_INFO, "Test laboratuvari bu istemci derlemesinde kapali.")
            return
        if not net.SendDevTestLab(self.sequence, action, station, param):
            chat.AppendChat(chat.CHAT_TYPE_INFO, "Test istegi gonderilemedi; oyun baglantisini kontrol edin.")

    def OnEnter(self):
        self._send(ACTION_ENTER)

    def OnExit(self):
        self._send(ACTION_EXIT)

    def OnReset(self):
        self._send(ACTION_RESET)

    def OnSpawnStation(self, station, param):
        self._send(ACTION_SPAWN_STATION, station, param)

    def OnLoadKit(self, kit_tier):
        self._send(ACTION_LOAD_KIT, 0, kit_tier)

    def OnDungeonStart(self):
        self._send(ACTION_DUNGEON_START)

    def OnDungeonReset(self):
        self._send(ACTION_DUNGEON_RESET)

    def UpdateInfo(self, in_lab, active_station, dungeon_stage, dps, total_damage, last_hit, hit_count, remaining_mobs):
        self.in_lab = in_lab
        self.active_station = active_station
        self.dungeon_stage = dungeon_stage
        self.dps = dps
        self.total_damage = total_damage
        self.last_hit = last_hit
        self.hit_count = hit_count

        if in_lab:
            self.lbl_status.SetText("Durum: Test Alanında (İzole Arena #112)")
        else:
            self.lbl_status.SetText("Durum: Test Alanı Dışında")

        stage_names = {
            DUNGEON_IDLE: "Beklemede",
            DUNGEON_STAGE1: "Aşama 1 (Mob: %d)" % remaining_mobs,
            DUNGEON_STAGE2: "Aşama 2 (Metin)",
            DUNGEON_STAGE3: "Aşama 3 (Boss)",
            DUNGEON_COMPLETED: "Tamamlandı!",
        }
        self.lbl_dungeon_state.SetText("Zindan: %s" % stage_names.get(dungeon_stage, "Bilinmiyor"))

        self.lbl_dps.SetText("DPS: %s  |  Son Vuruş: %s" % (format(dps, ","), format(last_hit, ",")))
        self.lbl_total.SetText("Toplam Hasar: %s  |  İsabet: %d" % (format(total_damage, ","), hit_count))

    def Open(self):
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True
