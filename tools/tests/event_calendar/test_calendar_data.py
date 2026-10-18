"""C4.1: the shipped schedule file follows the server's rules and the client model reads server time right."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "m2dev-client" / "assets" / "root"))
import eventcalendardata as data  # noqa: E402

SCHEDULE = ROOT / "m2dev-server" / "share" / "conf" / "event_calendar.txt"
KINDS = {"exp": 1, "drop": 2, "gold": 3, "ox": 4}


def parse_schedule():
    entries = []
    for number, raw in enumerate(SCHEDULE.read_text(encoding="utf-8").splitlines(), 1):
        if not raw or raw.startswith("#"):
            continue
        cols = raw.split("\t")
        assert len(cols) == 8, "line %d: expected 8 tab-separated columns" % number
        start_h, start_m = map(int, cols[2].split(":"))
        end_h, end_m = map(int, cols[3].split(":"))
        entry = dict(id=int(cols[0]), weekday=int(cols[1]) - 1, start=start_h * 60 + start_m,
                     end=end_h * 60 + end_m, kind=KINDS[cols[4]], value=int(cols[5]), tr=cols[6], en=cols[7])
        assert 0 <= entry["weekday"] < 7 and 0 <= entry["start"] < entry["end"] <= 1440, "line %d" % number
        assert 1 <= entry["value"] <= 300, "line %d" % number
        assert 0 < len(entry["tr"].encode("utf-8")) < 48 and 0 < len(entry["en"].encode("utf-8")) < 48, "line %d" % number
        entries.append(entry)
    return entries


class ScheduleFile(unittest.TestCase):
    def test_rules_match_the_server_loader(self):
        entries = parse_schedule()
        self.assertTrue(0 < len(entries) <= 32)
        ids = [e["id"] for e in entries]
        self.assertEqual(len(ids), len(set(ids)))
        for i, a in enumerate(entries):
            for b in entries[i + 1:]:
                same = a["kind"] == b["kind"] and a["weekday"] == b["weekday"]
                self.assertFalse(same and a["start"] < b["end"] and b["start"] < a["end"], (a["id"], b["id"]))


class Snapshot(unittest.TestCase):
    # 2026-10-16 18:30:00 UTC is a Friday; with +180 minutes the server clock reads 21:30.
    FRIDAY_UTC = 1792175400

    def make(self, rows):
        return data.Snapshot(self.FRIDAY_UTC, 180, 25, 0, 0, rows, receivedAt=100.0)

    def test_server_clock_not_client_clock(self):
        snap = self.make([])
        self.assertEqual(snap.ServerLocal(100.0), (4, 21 * 60 + 30, 0))
        self.assertEqual(snap.ServerLocal(100.0 + 3 * 3600), (5, 30, 0))   # crosses midnight into Saturday

    def test_running_and_next(self):
        rows = [(2, 4, 1200, 1380, 1, 25, "Cuma", "Friday"), (5, 5, 840, 1080, 2, 20, "Cumartesi", "Saturday")]
        snap = self.make(rows)
        self.assertEqual([e["id"] for e in snap.Running(100.0)], [2])
        entry, minutes = snap.Next(100.0)
        self.assertEqual(entry["id"], 5)
        self.assertEqual(minutes, (24 * 60 - (21 * 60 + 30)) + 14 * 60)
        self.assertEqual(snap.ActiveBonus(data.KIND_EXP), 25)
        self.assertEqual(snap.ActiveBonus(data.KIND_GOLD), 0)

    def test_entries_sorted_per_day(self):
        rows = [(3, 6, 1200, 1300, 1, 10, "b", "b"), (4, 6, 600, 700, 2, 10, "a", "a")]
        self.assertEqual([e["id"] for e in self.make(rows).EntriesOn(6)], [4, 3])


class OxQuestions(unittest.TestCase):
    """C4.2: the server loader accepts the shipped questions and every level can fill its rounds."""
    PATH = ROOT / "m2dev-server" / "share" / "conf" / "ox_quiz_tr.txt"

    def test_format_and_coverage(self):
        per_level = {1: 0, 2: 0, 3: 0}
        answers = {"O": 0, "X": 0}
        seen = set()
        for number, raw in enumerate(self.PATH.read_text(encoding="utf-8").splitlines(), 1):
            if not raw or raw.startswith("#"):
                continue
            level, answer, text = raw.split("	", 2)
            self.assertIn(level, ("1", "2", "3"), number)
            self.assertIn(answer, ("O", "X"), number)
            self.assertTrue(0 < len(text.encode("utf-8")) < 160, number)
            self.assertNotIn(text, seen, number)
            seen.add(text)
            per_level[int(level)] += 1
            answers[answer] += 1
        # Fifteen rounds draw five questions per level; each level needs more than that.
        for level, count in per_level.items():
            self.assertGreaterEqual(count, 8, level)
        # Neither side may be a safe default.
        self.assertGreater(min(answers.values()) / float(sum(answers.values())), 0.3)


class SeasonPassFile(unittest.TestCase):
    """D5.3: the season file follows CBattlePassManager::Load and pays only real, active items."""
    PATH = ROOT / "m2dev-server" / "share" / "conf" / "season_pass.txt"
    PROTO = ROOT / "m2dev-server" / "share" / "conf" / "item_proto.txt"
    RETIRED = ROOT / "m2dev-server-src" / "src" / "game" / "retired_content_policy.h"
    TYPES = {"monster", "stone", "boss", "switch", "refine", "biologist"}

    def retired(self):
        import re
        text = self.RETIRED.read_text(encoding="utf-8")
        items = text[text.index("Items[]"):text.index("EventFlags[]")]
        return [(int(a), int(b)) for a, b in re.findall(r"\{(\d+), (\d+)\}", items)]

    def test_rows(self):
        protos = set()
        for line in self.PROTO.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
            head = line.split("\t", 1)[0]
            if head.isdigit():
                protos.add(int(head))
        retired = self.retired()
        seasons, tiers, missions = [], [], {}
        for raw in self.PATH.read_text(encoding="utf-8").splitlines():
            if not raw or raw.startswith("#"):
                continue
            cols = raw.split("\t")
            if cols[0] == "season":
                self.assertEqual(len(cols), 5)
                self.assertLess(cols[2], cols[3])
                seasons.append(int(cols[1]))
            elif cols[0] == "tier":
                self.assertEqual(len(cols), 5)
                tier, exp, vnum, count = map(int, cols[1:])
                self.assertEqual(tier, len(tiers) + 1)
                self.assertTrue(not tiers or exp > tiers[-1][1], tier)
                self.assertIn(vnum, protos, "tier %d pays a missing item" % tier)
                self.assertFalse(any(a <= vnum <= b for a, b in retired), "tier %d pays a retired item" % tier)
                self.assertTrue(1 <= count <= 200)
                tiers.append((tier, exp))
            elif cols[0] == "mission":
                self.assertEqual(len(cols), 7)
                mission_id = int(cols[1])
                self.assertNotIn(mission_id, missions)
                self.assertIn(cols[2], ("season", "daily", "weekly"))
                self.assertIn(cols[3], self.TYPES)
                self.assertTrue(int(cols[4]) > 0 and 0 < int(cols[5]) <= 100000)
                missions[mission_id] = (cols[2], int(cols[5]))
            else:
                self.fail("unknown row " + cols[0])
        self.assertEqual(len(seasons), 1)
        self.assertTrue(0 < len(tiers) <= 30 and 0 < len(missions) <= 48)
        # The last tier must be reachable in a six-week season by daily and weekly play alone.
        daily = sum(exp for period, exp in missions.values() if period == "daily")
        weekly = sum(exp for period, exp in missions.values() if period == "weekly")
        self.assertGreaterEqual(daily * 42 + weekly * 6, tiers[-1][1])


if __name__ == "__main__":
    unittest.main(verbosity=1)
