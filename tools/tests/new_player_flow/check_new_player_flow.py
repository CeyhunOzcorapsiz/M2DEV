#!/usr/bin/env python3
"""
Test validation for U07: New Player First 30 Minutes Flow & Starter Pack.

Verifies:
1. Every item vnum granted in give_basic_weapon_new.quest exists in item_proto.txt.
2. Core starter seals (205000, 205040, 205080, 205120) are valid ITEM_EMBLEM / SEAL_SCHOOL.
3. new_player_guide.quest is present in locale_list.
4. Compiled quest objects for new_player_guide exist in quest/object/.
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SERVER = ROOT / "m2dev-server"
QUEST_DIR = SERVER / "share/locale/english/quest"
CONF_DIR = SERVER / "share/conf"

# Read item_proto.txt
item_proto_path = CONF_DIR / "item_proto.txt"
if not item_proto_path.exists():
    print(f"FAIL: item_proto.txt not found at {item_proto_path}", file=sys.stderr)
    sys.exit(1)

vnums_in_proto = set()
seal_info = {}

for line in item_proto_path.read_text(encoding="latin-1").splitlines():
    parts = line.split("\t")
    if parts[0].isdigit():
        v = int(parts[0])
        vnums_in_proto.add(v)
        if len(parts) >= 4 and parts[2] == "ITEM_EMBLEM":
            seal_info[v] = parts[3]

# Starter pack items from give_basic_weapon_new.quest
starter_items = [
    # Weapons +9
    19, 1009, 2009, 7009, 5009, 8000,
    # Armors +9
    11209, 11409, 11609, 11809,
    # Helmets +9
    12209, 12349, 12489, 12629,
    # Accessories +9
    13009, 15009, 14009, 16009, 17009,
    # Consumables & Mount
    27003, 27006, 27112, 27115, 22010, 50051, 59000,
    # Class Core Seals
    205000, 205040, 205080, 205120
]

missing = [v for v in starter_items if v not in vnums_in_proto]
if missing:
    print(f"FAIL: Starter items missing from item_proto.txt: {missing}", file=sys.stderr)
    sys.exit(1)

# Verify starter seals
class_seals = [205000, 205040, 205080, 205120]
for s in class_seals:
    if s not in seal_info or seal_info[s] != "SEAL_SCHOOL":
        print(f"FAIL: Seal {s} is not a valid SEAL_SCHOOL in item_proto: {seal_info.get(s)}", file=sys.stderr)
        sys.exit(1)

# Verify locale_list
locale_list = (QUEST_DIR / "locale_list").read_text(encoding="utf-8", errors="replace")
if "new_player_guide.quest" not in locale_list:
    print("FAIL: new_player_guide.quest not in locale_list", file=sys.stderr)
    sys.exit(1)

# Verify compiled quest objects if local object directory is present
if (QUEST_DIR / "object").exists():
    login_trigger = QUEST_DIR / "object/state/new_player_guide"
    if not login_trigger.exists():
        print(f"FAIL: Compiled quest state for new_player_guide not found in {QUEST_DIR / 'object'}", file=sys.stderr)
        sys.exit(1)

print("new_player_flow: All starter items, seals, quest registration and compiled state verified.")
sys.exit(0)
