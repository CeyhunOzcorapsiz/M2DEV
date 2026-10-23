# -*- coding: utf-8 -*-
"""Rün Çemberi (K29): six runes on a ring, neighbours pass signals to each other, plus one skill
rune per attack skill. Runes are items in the seal vault window; the server validates every
change (net.SendRune) and reports the live state (signals collected, cooldowns, levels)."""

import math

import app
import item
import net
import player
import skill
import ui

import runedata
import uimodern
from uiyesim import *

CIRCLE, SKILLS = 6, 6
CIRCLE_CELL, SKILL_CELL = 14, 20          # after the 14 seal slots (common/rune_packets.h)
VAULT_CELLS = 960
PLACE, REMOVE, DESIGN, FEED = 1, 2, 3, 4
# Workshop (common/rune_rules.h): dust item, design cost (circle, skill); dust fed per click.
DUST_VNUM = 300900
DESIGN_COST = (30, 50)
FEED_STEP = 10
NO_CELL = 0xFFFF
SLOT = 54
RING = 112
BAG_ROWS = 7
# Skills of each subclass (common/emblem_rules.h Emblem::Skills): (job, group) -> vnums.
SUBCLASS_SKILLS = {(0, 1): (1, 2, 3, 4, 5, 0), (0, 2): (16, 17, 18, 19, 20, 0),
                   (1, 1): (31, 32, 33, 34, 35, 0), (1, 2): (46, 47, 48, 49, 50, 0),
                   (2, 1): (61, 62, 63, 64, 65, 66), (2, 2): (76, 77, 78, 79, 80, 81),
                   (3, 1): (91, 92, 93, 94, 95, 96), (3, 2): (106, 107, 108, 109, 110, 111)}
SIGNAL = {"spark": ("Kıvılcım", "Spark", 0xFFE8B04A), "echo": ("Yankı", "Echo", 0xFF7FD3B6),
          "essence": ("Öz", "Essence", 0xFF9ED36A), "shadow": ("Gölge", "Shadow", 0xFFA48BD8),
          "pulse": ("Nabız", "Pulse", 0xFFE88A7A)}
TRIGGER = {"crit": ("Kritik vuruş", "Critical hit"), "kill": ("Öldürme", "Kill"),
           "skill_cast": ("Beceri kullanımı", "Skill cast"), "dodge_or_block": ("Kaçınma / blok", "Dodge / block"),
           "stage_clear": ("Aşama temizleme", "Stage clear")}
TEXT = {
    "title": ("Rün Çemberi", "Rune Circle"), "bag": ("RÜN ÇANTASI", "RUNE BAG"), "skills": ("BECERİ RÜNLERİ", "SKILL RUNES"),
    "core": ("Çekirdek", "Core"), "empty_bag": ("Kasada rün yok.", "No runes in the vault."),
    "hint": ("Çantadan bir rün seç, sonra yuvaya tıkla.", "Pick a rune, then click a slot."),
    "remove": ("Çıkar", "Remove"), "awaken": ("Uyanış (Sv5)", "Awakened (Lv5)"),
    "in": ("Girdi", "Needs"), "out": ("Yayar", "Emits"), "trigger": ("Tetik", "Trigger"),
    "skill_rune": ("Beceri rünü", "Skill rune"), "circle_rune": ("Çember rünü", "Circle rune"),
    "wrong_kind_skill": ("Beceri rünleri alttaki beceri yuvalarına takılır.", "Skill runes go into the skill slots below."),
    "wrong_kind_circle": ("Çember rünleri çemberdeki yuvalara takılır.", "Circle runes go into the circle."),
    "level": ("Sv", "Lv"),
    "workshop": ("Atölye", "Workshop"), "bag_button": ("Çanta", "Bag"), "dust": ("Rün Tozu: %d", "Rune Dust: %d"),
    "design": ("Tasarla (%d)", "Design (%d)"), "feed": ("Besle +%d", "Feed +%d"), "owned": ("sende var", "owned"),
    "cost": ("%d toz", "%d dust"),
    "workshop_hint": ("Bir rün seç ve tozla tasarla. Takılı bir rünü seçip tozla besle.", "Pick a rune to design it with dust, or feed a worn rune."),
}
STATUS = (("Tamam.", "Done."), ("Savaşta, ticarette veya depo açıkken rün değiştirilemez.", "Runes cannot change in combat, trade or storage."),
          ("İstek geçersiz.", "Invalid request."), ("Bu eşya bir rün değil.", "This item is not a rune."),
          ("Bu rün bu tür yuvaya takılamaz.", "This rune does not fit this kind of slot."),
          ("Aynı rün iki kez takılamaz.", "The same rune cannot be worn twice."), ("Kasada boş yer yok.", "The vault is full."),
          ("Yeterli Rün Tozu yok.", "Not enough Rune Dust."), ("Bu rün zaten uyanmış.", "This rune is already awakened."))


def Turkish():
    try:
        return not app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en")
    except Exception:
        return True


def L(key):
    return TEXT[key][0 if Turkish() else 1]


def RuneOf(vnum):
    return runedata.RUNES.get(vnum - runedata.VNUM_BASE) if vnum and runedata.VNUM_BASE <= vnum < runedata.VNUM_BASE + 1000 else None


def Name(rune):
    return rune["tr"] if Turkish() else rune["en"]


def Icon(vnum):
    try:
        item.SelectItem(vnum)
        return item.GetIconImageFileName()
    except Exception:
        return ""


class RuneSlot(Frame):
    """One socket: rune icon, level, signal counter and a cooldown veil."""

    def __init__(self, parent, size):
        Frame.__init__(self, parent, fill=C_INPUT, edge=C_EDGE, clickable=True)
        self.SetSize(size, size)
        self.size = size
        self.icon = ui.ImageBox()
        self.icon.SetParent(self)
        self.icon.AddFlag("not_pick")
        self.icon.SetPosition((size - 32) // 2, (size - 32) // 2)
        self.veil = Rect(self, 1, 1, size - 2, 0, 0xA0000000)
        self.level = Text(self, "", size - 4, size - 14, "small", C_BRASS)
        self.level.SetHorizontalAlignRight()
        self.counter = Text(self, "", 4, 2, "small", C_TEXT)
        self.vnum = 0

    def SetRune(self, vnum):
        self.vnum = vnum
        path = Icon(vnum) if vnum else ""
        if path:
            self.icon.LoadImage(path)
            self.icon.Show()
        else:
            self.icon.Hide()
        if not vnum:
            self.level.SetText("")
            self.counter.SetText("")
            self.veil.SetSize(self.size - 2, 0)

    def SetLive(self, level, counter, need, cooldown, icd):
        self.level.SetText("%s%d" % (L("level"), level) if self.vnum and level else "")
        self.counter.SetText("%d/%d" % (counter, need) if self.vnum and need else "")
        share = float(cooldown) / icd if icd else 0.0
        self.veil.SetSize(self.size - 2, int((self.size - 2) * max(0.0, min(1.0, share))))


class RuneCircleWindow(uimodern.ModernBoardWithTitleBar):
    W, H = 640, 470
    CX, CY = 184, 214

    def __init__(self):
        uimodern.ModernBoardWithTitleBar.__init__(self)
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetSize(self.W, self.H)
        self.SetTitleName(L("title"))
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.sequence = 0
        self.live = [(0, 0, 0, 0)] * (CIRCLE + SKILLS)
        self.bag = []                 # (cell, vnum)
        self.bagPage = 0
        self.selectedCell = None      # vault cell of the picked bag rune
        self.selectedSlot = None      # worn slot picked for removal
        self.workshop = False         # right column: rune bag or workshop catalogue
        self.selectedDesign = None    # catalogue id picked in the workshop
        self.nextRefresh = 0.0
        self.__Build()

    def __del__(self):
        uimodern.ModernBoardWithTitleBar.__del__(self)

    # ------------------------------------------------------------------ layout
    def __SlotCenter(self, i):
        angle = math.radians(-90 + i * 60)
        return int(self.CX + math.cos(angle) * RING), int(self.CY + math.sin(angle) * RING)

    def __Build(self):
        self.ringShade = Rect(self, self.CX - 150, self.CY - 150, 300, 300, 0x00000000)
        # Links between neighbours: a dotted path that lights up when one feeds the other.
        self.links = []
        for i in range(CIRCLE):
            ax, ay = self.__SlotCenter(i)
            bx, by = self.__SlotCenter((i + 1) % CIRCLE)
            dots = []
            for k in range(1, 8):
                t = k / 8.0
                dots.append(Rect(self, int(ax + (bx - ax) * t) - 2, int(ay + (by - ay) * t) - 2, 4, 4, C_EDGE))
            self.links.append(dots)
        core = Frame(self, fill=C_CARD, edge=C_BRASS)
        core.SetSize(84, 84)
        core.SetPosition(self.CX - 42, self.CY - 42)
        self.core = core
        self.coreText = Text(core, L("core"), 42, 34, "small", C_BRASS)
        self.coreText.SetHorizontalAlignCenter()
        self.coreSub = Text(core, "", 42, 50, "small", C_MUTED)
        self.coreSub.SetHorizontalAlignCenter()

        self.circleSlots = []
        for i in range(CIRCLE):
            slot = RuneSlot(self, SLOT)
            x, y = self.__SlotCenter(i)
            slot.SetPosition(x - SLOT // 2, y - SLOT // 2)
            slot.SetEvent(lambda index=i: self.__OnSlot(index))
            slot.OnMouseOverIn = lambda index=i, s=slot: (Frame.OnMouseOverIn(s), self.__ShowCard(self.circleSlots[index].vnum))
            self.circleSlots.append(slot)

        Text(self, L("skills"), 20, 368, "small", C_BRASS)
        self.skillSlots, self.skillNames = [], []
        for i in range(SKILLS):
            slot = RuneSlot(self, 40)
            slot.SetPosition(20 + i * 56, 386)
            slot.SetEvent(lambda index=i: self.__OnSlot(CIRCLE + index))
            slot.OnMouseOverIn = lambda index=i, s=slot: (Frame.OnMouseOverIn(s), self.__ShowCard(self.skillSlots[index].vnum))
            self.skillSlots.append(slot)
            name = Text(self, "", 40 + i * 56, 428, "small", C_MUTED)
            name.SetHorizontalAlignCenter()
            self.skillNames.append(name)

        # Right column: bag and card.
        x0 = 372
        Rect(self, x0 - 12, 40, 1, self.H - 60, C_EDGE)
        self.columnTitle = Text(self, L("bag"), x0, 40, "small", C_BRASS)
        self.dustText = Text(self, "", self.W - 112, 40, "small", C_MUTED)
        self.dustText.SetHorizontalAlignRight()
        self.modeButton = TextButton(self, L("workshop"), font="small")
        self.modeButton.SetSize(80, 20)
        self.modeButton.SetPosition(self.W - 100, 36)
        self.modeButton.SetEvent(ui.__mem_func__(self.__ToggleWorkshop))
        self.bagRows = []
        for r in range(BAG_ROWS):
            row = Frame(self, fill=C_CARD, edge=C_EDGE, clickable=True)
            row.SetSize(self.W - x0 - 20, 28)
            row.SetPosition(x0, 60 + r * 32)
            row.icon = ui.ExpandedImageBox()
            row.icon.SetParent(row)
            row.icon.AddFlag("not_pick")
            row.icon.SetPosition(2, 2)
            row.label = Text(row, "", 32, 6, "body", C_TEXT)
            row.kind = Text(row, "", self.W - x0 - 28, 7, "small", C_MUTED)
            row.kind.SetHorizontalAlignRight()
            row.SetEvent(lambda index=r: self.__OnBag(index))
            row.OnMouseOverIn = lambda index=r, f=row: (Frame.OnMouseOverIn(f), self.__ShowCard(self.__BagVnum(index)))
            self.bagRows.append(row)
        self.bagEmpty = Text(self, L("empty_bag"), x0, 66, "small", C_MUTED)
        self.prev = TextButton(self, "<")
        self.prev.SetSize(28, 22)
        self.prev.SetPosition(x0, 60 + BAG_ROWS * 32)
        self.prev.SetEvent(lambda: self.__Page(-1))
        self.next = TextButton(self, ">")
        self.next.SetSize(28, 22)
        self.next.SetPosition(x0 + 34, 60 + BAG_ROWS * 32)
        self.next.SetEvent(lambda: self.__Page(1))
        self.pageText = Text(self, "", x0 + 72, 64 + BAG_ROWS * 32, "small", C_MUTED)
        self.designButton = TextButton(self, "", primary=True, font="small")
        self.designButton.SetSize(110, 22)
        self.designButton.SetPosition(self.W - 130, 60 + BAG_ROWS * 32)
        self.designButton.SetEvent(ui.__mem_func__(self.__Design))
        self.designButton.Hide()

        card = Frame(self, fill=C_INPUT, edge=C_EDGE)
        card.SetSize(self.W - x0 - 20, 150)
        card.SetPosition(x0, 318)
        self.card = card
        self.cardTitle = Text(card, "", 10, 8, "bold", C_BRASS)
        self.cardKind = Text(card, "", card.GetWidth() - 10, 10, "small", C_MUTED)
        self.cardKind.SetHorizontalAlignRight()
        self.cardLines = [Text(card, "", 10, 30 + k * 15, "small", C_TEXT) for k in range(8)]

        self.removeButton = TextButton(self, L("remove"))
        self.removeButton.SetSize(80, 24)
        self.removeButton.SetPosition(20, 40)
        self.removeButton.SetEvent(ui.__mem_func__(self.__Remove))
        self.removeButton.Hide()
        self.feedButton = TextButton(self, L("feed") % FEED_STEP)
        self.feedButton.SetSize(80, 24)
        self.feedButton.SetPosition(106, 40)
        self.feedButton.SetEvent(ui.__mem_func__(self.__Feed))
        self.feedButton.Hide()
        self.status = Text(self, L("hint"), 20, self.H - 22, "small", C_MUTED)

    # ------------------------------------------------------------------ data
    def __Worn(self, index):
        cell = player.DRAGON_SOUL_EQUIPMENT_SLOT_START + (CIRCLE_CELL + index if index < CIRCLE else SKILL_CELL + index - CIRCLE)
        return player.GetItemIndex(player.INVENTORY, cell)

    def __BagVnum(self, row):
        index = self.bagPage * BAG_ROWS + row
        return self.bag[index][1] if index < len(self.bag) else 0

    def Refresh(self):
        self.bag = []
        for cell in range(VAULT_CELLS):
            vnum = player.GetItemIndex(player.DRAGON_SOUL_INVENTORY, cell)
            if RuneOf(vnum):
                self.bag.append((cell, vnum))
        pages = max(1, (len(self.bag) + BAG_ROWS - 1) // BAG_ROWS)
        if not self.workshop:
            self.bagPage = min(self.bagPage, pages - 1)
        if self.selectedCell is not None and all(cell != self.selectedCell for cell, _ in self.bag):
            self.selectedCell = None
        if self.workshop:
            pages = self.__PaintWorkshop()
        else:
            for r, row in enumerate(self.bagRows):
                index = self.bagPage * BAG_ROWS + r
                if index >= len(self.bag):
                    row.Hide()
                    continue
                cell, vnum = self.bag[index]
                rune = RuneOf(vnum)
                self.__PaintRow(row, vnum, Name(rune), L("skill_rune") if rune["skill"] else L("circle_rune"), cell == self.selectedCell)
            self.bagEmpty.Show() if not self.bag else self.bagEmpty.Hide()
            self.designButton.Hide()
        self.pageText.SetText("%d / %d" % (self.bagPage + 1, pages))
        self.dustText.SetText(L("dust") % self.__Dust())
        for i, slot in enumerate(self.circleSlots):
            slot.SetRune(self.__Worn(i))
            slot.SetSelected(self.selectedSlot == i)
        skills = SUBCLASS_SKILLS.get((self.__Job(), net.GetMainActorSkillGroup()), (0,) * SKILLS)
        for i, slot in enumerate(self.skillSlots):
            slot.SetRune(self.__Worn(CIRCLE + i))
            slot.SetSelected(self.selectedSlot == CIRCLE + i)
            slot.SetEnabled(bool(skills[i]))
            name = ""
            if skills[i]:
                try:
                    name = skill.GetSkillName(skills[i])
                except Exception:
                    name = "%d" % (i + 1)
            self.skillNames[i].SetText(FitText(name, 52, Font("small")))
        worn = self.selectedSlot is not None and self.__Worn(self.selectedSlot)
        self.removeButton.Show() if worn else self.removeButton.Hide()
        self.feedButton.Show() if worn and self.selectedSlot < CIRCLE else self.feedButton.Hide()
        self.__PaintLive()
        self.__PaintLinks()

    def __PaintRow(self, row, vnum, label, kind, selected):
        row.label.SetText(label)
        row.kind.SetText(kind)
        path = Icon(vnum)
        if path:
            row.icon.LoadImage(path)
            row.icon.SetScale(0.75, 0.75)
            row.icon.Show()
        else:
            row.icon.Hide()
        row.SetSelected(selected)
        row.Show()

    def __Owned(self, vnum):
        return any(v == vnum for _, v in self.bag) or any(self.__Worn(i) == vnum for i in range(CIRCLE + SKILLS))

    def __PaintWorkshop(self):
        ids = sorted(runedata.RUNES)
        pages = max(1, (len(ids) + BAG_ROWS - 1) // BAG_ROWS)
        self.bagPage = min(self.bagPage, pages - 1)
        for r, row in enumerate(self.bagRows):
            index = self.bagPage * BAG_ROWS + r
            if index >= len(ids):
                row.Hide()
                continue
            rid = ids[index]
            rune = runedata.RUNES[rid]
            vnum = runedata.VNUM_BASE + rid
            kind = L("cost") % DESIGN_COST[1 if rune["skill"] else 0]
            if self.__Owned(vnum):
                kind = "%s  |  %s" % (L("owned"), kind)
            self.__PaintRow(row, vnum, Name(rune), kind, rid == self.selectedDesign)
        self.bagEmpty.Hide()
        if self.selectedDesign in runedata.RUNES:
            cost = DESIGN_COST[1 if runedata.RUNES[self.selectedDesign]["skill"] else 0]
            self.designButton.SetText(L("design") % cost)
            self.designButton.Show()
        else:
            self.designButton.Hide()
        return pages

    def __Dust(self):
        try:
            return player.GetItemCountByVnum(DUST_VNUM)
        except Exception:
            return 0

    def __Job(self):
        try:
            import chr
            return chr.RaceToJob(net.GetMainActorRace())
        except Exception:
            return -1

    def __PaintLinks(self):
        for i, dots in enumerate(self.links):
            a, b = RuneOf(self.circleSlots[i].vnum), RuneOf(self.circleSlots[(i + 1) % CIRCLE].vnum)
            color = C_EDGE
            for src, dst in ((a, b), (b, a)):
                if src and dst and src["emit"] != "none" and src["emit"] == dst["need"]:
                    color = SIGNAL[src["emit"]][2]
            for dot in dots:
                dot.SetColor(color)

    def __PaintLive(self):
        for i, slot in enumerate(self.circleSlots):
            rune, (level, counter, cooldown) = RuneOf(slot.vnum), self.live[i][1:4]
            slot.SetLive(level, counter, rune["count"] if rune and rune["trigger"] == "signal" else 0, cooldown, rune["icd"] if rune else 0)
        for i, slot in enumerate(self.skillSlots):
            slot.SetLive(0, 0, 0, 0, 0)
        worn = sum(1 for s in self.circleSlots if s.vnum)
        self.coreSub.SetText("%d / %d" % (worn, CIRCLE))

    def __ShowCard(self, vnum):
        rune = RuneOf(vnum)
        for line in self.cardLines:
            line.SetText("")
        if not rune:
            self.cardTitle.SetText("")
            self.cardKind.SetText("")
            return
        tr = Turkish()
        self.cardTitle.SetText(Name(rune))
        self.cardKind.SetText(L("skill_rune") if rune["skill"] else L("circle_rune"))
        lines = []
        if not rune["skill"]:
            if rune["trigger"] == "signal":
                lines.append(("%s: %d %s" % (L("in"), rune["count"], SIGNAL[rune["need"]][0 if tr else 1]), SIGNAL[rune["need"]][2]))
            else:
                lines.append(("%s: %s" % (L("trigger"), TRIGGER.get(rune["trigger"], ("", ""))[0 if tr else 1]), C_BRASS))
        width = self.card.GetWidth() - 20
        for text in Wrap(rune["desc_tr"] if tr else rune["desc_en"], width, Font("small")):
            lines.append((text, C_TEXT))
        if rune["emit"] != "none":
            lines.append(("%s: %s" % (L("out"), SIGNAL[rune["emit"]][0 if tr else 1]), SIGNAL[rune["emit"]][2]))
        awaken = rune["awaken_tr"] if tr else rune["awaken_en"]
        if awaken:
            for k, text in enumerate(Wrap("%s: %s" % (L("awaken"), awaken), width, Font("small"))):
                lines.append((text, C_JADE_TEXT))
        for line, (text, color) in zip(self.cardLines, lines):
            line.SetText(text)
            line.SetPackedFontColor(color)

    # ------------------------------------------------------------------ actions
    def __OnBag(self, row):
        index = self.bagPage * BAG_ROWS + row
        if self.workshop:
            ids = sorted(runedata.RUNES)
            if index < len(ids):
                self.selectedDesign = None if self.selectedDesign == ids[index] else ids[index]
                self.Refresh()
            return
        if index >= len(self.bag):
            return
        cell = self.bag[index][0]
        self.selectedCell = None if self.selectedCell == cell else cell
        self.selectedSlot = None
        self.Refresh()

    def __OnSlot(self, index):
        if self.selectedCell is not None:
            vnum = player.GetItemIndex(player.DRAGON_SOUL_INVENTORY, self.selectedCell)
            rune = RuneOf(vnum)
            if not rune:
                return
            if rune["skill"] != (index >= CIRCLE):
                self.__Status(L("wrong_kind_skill") if rune["skill"] else L("wrong_kind_circle"), C_BRASS)
                return
            self.__Send(PLACE, self.selectedCell, index)
            self.selectedCell = None
        else:
            self.selectedSlot = None if self.selectedSlot == index else index
        self.Refresh()

    def __Remove(self):
        if self.selectedSlot is not None:
            self.__Send(REMOVE, NO_CELL, self.selectedSlot)
            self.selectedSlot = None
            self.Refresh()

    def __ToggleWorkshop(self):
        self.workshop = not self.workshop
        self.bagPage = 0
        self.selectedCell = self.selectedDesign = None
        self.columnTitle.SetText(L("workshop").upper() if self.workshop else L("bag"))
        self.modeButton.SetText(L("bag_button") if self.workshop else L("workshop"))
        self.__Status(L("workshop_hint") if self.workshop else L("hint"))
        self.Refresh()

    def __Design(self):
        if self.selectedDesign in runedata.RUNES:
            self.__Send(DESIGN, self.selectedDesign, 0)

    def __Feed(self):
        if self.selectedSlot is not None and self.selectedSlot < CIRCLE and self.__Worn(self.selectedSlot):
            self.__Send(FEED, FEED_STEP, self.selectedSlot)

    def __Send(self, action, cell, slot):
        sender = getattr(net, "SendRune", None)
        if not sender:
            return
        self.sequence += 1
        sender(action, self.sequence, cell, slot)

    def __Page(self, step):
        count = len(runedata.RUNES) if self.workshop else len(self.bag)
        pages = max(1, (count + BAG_ROWS - 1) // BAG_ROWS)
        self.bagPage = (self.bagPage + step) % pages
        self.Refresh()

    def __Status(self, text, color=C_MUTED):
        self.status.SetText(text)
        self.status.SetPackedFontColor(color)

    # ------------------------------------------------------------------ server
    def OnResult(self, sequence, action, status, slot):
        text = STATUS[status][0 if Turkish() else 1] if 0 <= status < len(STATUS) else "?"
        self.__Status(text, C_JADE_TEXT if status == 0 else 0xFFC9706B)
        self.nextRefresh = 0.0

    def OnState(self, slots):
        self.live = list(slots)
        if self.IsShow():
            self.__PaintLive()

    def Open(self):
        self.SetCenterPosition()
        self.Refresh()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnUpdate(self):
        now = app.GetTime()
        if now >= self.nextRefresh:
            self.nextRefresh = now + 1.0
            self.Refresh()

    def OnPressEscapeKey(self):
        self.Close()
        return True
