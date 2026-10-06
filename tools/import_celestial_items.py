import os
import struct
from pathlib import Path

DECOMP_PROTO = r"c:\Users\Ceyhun\Desktop\M2DEV\Celestial_extracted\item_proto_decompressed.bin"
ITEM_PROTO_PATH = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\conf\item_proto.txt"
ITEM_NAMES_PATH = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\conf\item_names.txt"
ITEM_NAMES_TR_PATH = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\conf\item_names_tr.txt"

ITEM_TYPES = {
    0: "ITEM_NONE", 1: "ITEM_WEAPON", 2: "ITEM_ARMOR", 3: "ITEM_USE", 4: "ITEM_AUTOUSE",
    5: "ITEM_MATERIAL", 6: "ITEM_SPECIAL", 7: "ITEM_TOOL", 8: "ITEM_LOTTERY", 9: "ITEM_ELK",
    10: "ITEM_METIN", 11: "ITEM_CONTAINER", 12: "ITEM_FISH", 13: "ITEM_ROD", 14: "ITEM_RESOURCE",
    15: "ITEM_CAMPFIRE", 16: "ITEM_UNIQUE", 17: "ITEM_SKILLBOOK", 18: "ITEM_QUEST", 19: "ITEM_POLYMORPH",
    20: "ITEM_TREASURE_BOX", 21: "ITEM_TREASURE_KEY", 22: "ITEM_SKILLFORGET", 23: "ITEM_GIFTBOX",
    24: "ITEM_PICK", 25: "ITEM_HAIR", 26: "ITEM_TOTEM", 27: "ITEM_BLEND", 28: "ITEM_COSTUME",
    29: "ITEM_DS", 30: "ITEM_SPECIAL_DS", 31: "ITEM_EXTRACT", 32: "ITEM_SECONDARY_COIN", 33: "ITEM_RING", 34: "ITEM_BELT"
}

SUB_WEAPON = {
    0: "WEAPON_SWORD", 1: "WEAPON_DAGGER", 2: "WEAPON_BOW", 3: "WEAPON_TWO_HANDED",
    4: "WEAPON_BELL", 5: "WEAPON_FAN", 6: "WEAPON_ARROW", 7: "WEAPON_MOUNT_SPEAR"
}

SUB_ARMOR = {
    0: "ARMOR_BODY", 1: "ARMOR_HEAD", 2: "ARMOR_SHIELD", 3: "ARMOR_WRIST",
    4: "ARMOR_FOOTS", 5: "ARMOR_NECK", 6: "ARMOR_EAR"
}

LIMIT_TYPES = {
    0: "LIMIT_NONE", 1: "LEVEL", 2: "STR", 3: "DEX", 4: "INT", 5: "CON",
    6: "REAL_TIME", 7: "REAL_TIME_FIRST_USE", 8: "TIMER_BASED_ON_WEAR"
}

APPLY_TYPES = {
    0: "APPLY_NONE", 1: "APPLY_MAX_HP", 2: "APPLY_MAX_SP", 3: "APPLY_CON", 4: "APPLY_INT",
    5: "APPLY_STR", 6: "APPLY_DEX", 7: "APPLY_ATT_SPEED", 8: "APPLY_MOV_SPEED", 9: "APPLY_CAST_SPEED",
    10: "APPLY_HP_REGEN", 11: "APPLY_SP_REGEN", 12: "APPLY_POISON_PCT", 13: "APPLY_STUN_PCT",
    14: "APPLY_SLOW_PCT", 15: "APPLY_CRITICAL_PCT", 16: "APPLY_PENETRATE_PCT", 17: "APPLY_ATTBONUS_HUMAN",
    18: "APPLY_ATTBONUS_ANIMAL", 19: "APPLY_ATTBONUS_ORC", 20: "APPLY_ATTBONUS_MILGYO", 21: "APPLY_ATTBONUS_UNDEAD",
    22: "APPLY_ATTBONUS_DEVIL", 23: "APPLY_STEAL_HP", 24: "APPLY_STEAL_SP", 25: "APPLY_MANA_BURN_PCT",
    26: "APPLY_DAMAGE_SP_RECOVER", 27: "APPLY_BLOCK", 28: "APPLY_DODGE", 29: "APPLY_RESIST_SWORD",
    30: "APPLY_RESIST_TWOHAND", 31: "APPLY_RESIST_DAGGER", 32: "APPLY_RESIST_BELL", 33: "APPLY_RESIST_FAN",
    34: "APPLY_RESIST_BOW", 35: "APPLY_RESIST_FIRE", 36: "APPLY_RESIST_ELEC", 37: "APPLY_RESIST_MAGIC",
    38: "APPLY_RESIST_WIND", 39: "APPLY_REFLECT_MELEE", 40: "APPLY_REFLECT_CURSE", 41: "APPLY_POISON_REDUCE",
    42: "APPLY_KILL_SP_RECOVER", 43: "APPLY_EXP_DOUBLE_BONUS", 44: "APPLY_GOLD_DOUBLE_BONUS",
    45: "APPLY_ITEM_DROP_BONUS", 46: "APPLY_POTION_BONUS", 47: "APPLY_KILL_HP_RECOVER", 48: "APPLY_IMMUNE_STUN",
    49: "APPLY_IMMUNE_SLOW", 50: "APPLY_IMMUNE_FALL", 51: "APPLY_SKILL", 52: "APPLY_BOW_DISTANCE",
    53: "APPLY_ATT_GRADE_BONUS", 54: "APPLY_DEF_GRADE_BONUS", 55: "APPLY_MAGIC_ATT_GRADE",
    56: "APPLY_MAGIC_DEF_GRADE", 57: "APPLY_CURSE_PCT", 58: "APPLY_MAX_STAMINA",
    59: "APPLY_ATTBONUS_WARRIOR", 60: "APPLY_ATTBONUS_ASSASSIN", 61: "APPLY_ATTBONUS_SURA",
    62: "APPLY_ATTBONUS_SHAMAN", 63: "APPLY_ATTBONUS_MONSTER"
}

ANTI_MAP = [
    (1, "ANTI_FEMALE"), (2, "ANTI_MALE"), (4, "ANTI_MUSA"), (8, "ANTI_ASSASSIN"),
    (16, "ANTI_SURA"), (32, "ANTI_MUDANG"), (64, "ANTI_GET"), (128, "ANTI_DROP"),
    (256, "ANTI_SELL"), (512, "ANTI_EMPIRE_A"), (1024, "ANTI_EMPIRE_B"),
    (2048, "ANTI_EMPIRE_C"), (4096, "ANTI_SAVE"), (8192, "ANTI_GIVE"),
    (16384, "ANTI_PKDROP"), (32768, "ANTI_STACK"), (65536, "ANTI_MYSHOP"),
    (131072, "ANTI_SAFEBOX")
]

WEAR_MAP = [
    (1, "WEAR_BODY"), (2, "WEAR_HEAD"), (4, "WEAR_FOOTS"), (8, "WEAR_WRIST"),
    (16, "WEAR_WEAPON"), (32, "WEAR_NECK"), (64, "WEAR_EAR"), (128, "WEAR_UNIQUE"),
    (256, "WEAR_SHIELD"), (512, "WEAR_ARROW")
]

def mask_to_str(val, mapping):
    flags = [name for mask, name in mapping if val & mask]
    return " | ".join(flags) if flags else "NONE"

def get_subtype_str(t, st):
    if t == 1: # WEAPON
        return SUB_WEAPON.get(st, "0")
    if t == 2: # ARMOR
        return SUB_ARMOR.get(st, "0")
    return str(st)

def main():
    existing_vnums = set()
    with open(ITEM_PROTO_PATH, "r", encoding="latin-1") as f:
        for line in f:
            parts = line.strip().split("\t")
            if parts and parts[0].isdigit():
                existing_vnums.add(int(parts[0]))

    print(f"Server currently has {len(existing_vnums)} items in item_proto.txt")

    with open(DECOMP_PROTO, "rb") as f:
        raw_data = f.read()

    stride = 156
    total_items = len(raw_data) // stride
    print(f"Reading {total_items} items from decompressed Celestial item_proto...")

    imported_proto_lines = []
    imported_names_lines = []
    imported_tr_names_lines = []

    # Target item ranges for Celestial World:
    # 810-819 (Zin Daggers)
    # 2500-2509 (Dragon God Bow)
    # 3200-3209 (Dragon God Blade)
    # 3230-3239 (Zin Blade)
    # 8230-8239 (Zin 2H Blade)
    # 9500-9509 (Soul Sword)
    # 9540-9549 (Deathbringer)
    # 14220-14229 (Drachengottarmband)
    # 15240-15249 (Drachenhautschuhe)
    # 15260-15269 (Drachengottschuhe)
    # 91000-91009 (Drachengotthelm)
    # 92000-92009 (Drachengottschild)
    # 113120-113129 (Drachengoldschild)
    # 114200-114209 (Drachengoldarmband)
    # 116200-116209 (Drachengoldkette)
    # 116210-116219 (Drachengottkette)
    # 117200-117209 (Drachengoldohrringe)
    # 21973 (Zin-Hwang)
    # 30179, 30180 (Amulet/Symbol)
    # 85069, 85089, 85090 (Crystal balls)

    TARGET_VNUMS = set()
    for start, count in [
        (810, 10), (2500, 10), (3200, 10), (3230, 10), (8230, 10),
        (9500, 10), (9540, 10), (14220, 10), (15240, 10), (15260, 10),
        (91000, 10), (92000, 10), (113120, 10), (114200, 10), (116200, 10),
        (116210, 10), (117200, 10)
    ]:
        for v in range(start, start + count):
            TARGET_VNUMS.add(v)

    for v in [21973, 30179, 30180, 85069, 85089, 85090, 71020, 71030]:
        TARGET_VNUMS.add(v)

    for i in range(total_items):
        chunk = raw_data[i * stride : (i + 1) * stride]
        vnum = struct.unpack_from("<I", chunk, 0)[0]

        if vnum not in TARGET_VNUMS or vnum in existing_vnums:
            continue

        raw_name = chunk[8:32].split(b"\x00")[0].decode("latin-1", "replace").strip("'\"")
        raw_loc = chunk[33:57].split(b"\x00")[0].decode("latin-1", "replace").strip("'\"")
        name = raw_loc if raw_loc else raw_name
        if not name:
            name = f"Celestial Item {vnum}"

        bType, bSubType, bWeight, bSize = struct.unpack_from("<BBBB", chunk, 57)
        anti, flag, wear, immune = struct.unpack_from("<IIII", chunk, 61)
        gold, shop_price = struct.unpack_from("<II", chunk, 77)

        lim0_t, lim0_v = chunk[85], struct.unpack_from("<i", chunk, 86)[0]
        lim1_t, lim1_v = chunk[90], struct.unpack_from("<i", chunk, 91)[0]

        app0_t, app0_v = chunk[95], struct.unpack_from("<i", chunk, 96)[0]
        app1_t, app1_v = chunk[100], struct.unpack_from("<i", chunk, 101)[0]
        app2_t, app2_v = chunk[105], struct.unpack_from("<i", chunk, 106)[0]

        v0, v1, v2, v3, v4, v5 = struct.unpack_from("<iiiiii", chunk, 110)
        s0, s1, s2 = struct.unpack_from("<iii", chunk, 134)

        ref_vnum = struct.unpack_from("<I", chunk, 146)[0]
        ref_set = struct.unpack_from("<H", chunk, 150)[0]
        magic_pct = chunk[152]
        specular = chunk[153]
        socket_pct = chunk[154]

        # Fix if ref_vnum has crazy high number (offset)
        if ref_vnum > 999999:
            # Check if next +1 exists
            ref_vnum = vnum + 1 if (vnum % 10 != 9) else 0

        type_str = ITEM_TYPES.get(bType, "ITEM_NONE")
        subtype_str = get_subtype_str(bType, bSubType)
        anti_str = mask_to_str(anti, ANTI_MAP)
        wear_str = mask_to_str(wear, WEAR_MAP)
        lim0_str = LIMIT_TYPES.get(lim0_t, "LIMIT_NONE")
        lim1_str = LIMIT_TYPES.get(lim1_t, "LIMIT_NONE")
        app0_str = APPLY_TYPES.get(app0_t, "APPLY_NONE")
        app1_str = APPLY_TYPES.get(app1_t, "APPLY_NONE")
        app2_str = APPLY_TYPES.get(app2_t, "APPLY_NONE")

        proto_line = (
            f"{vnum}\t{name}\t{type_str}\t{subtype_str}\t{max(1, bSize)}\t"
            f"{anti_str}\tITEM_TUNABLE\t{wear_str}\tNONE\t"
            f"{max(1000, gold)}\t{max(1000, shop_price)}\t{ref_vnum}\t{ref_set if ref_vnum else 0}\t{magic_pct}\t"
            f"{lim0_str}\t{lim0_v}\t{lim1_str}\t{lim1_v}\t"
            f"{app0_str}\t{app0_v}\t{app1_str}\t{app1_v}\t{app2_str}\t{app2_v}\t"
            f"{v0}\t{v1}\t{v2}\t{v3}\t{v4}\t{v5}\t{specular}\t{socket_pct}\t0\n"
        )
        imported_proto_lines.append(proto_line)
        imported_names_lines.append(f"{vnum}\t{name}\n")
        imported_tr_names_lines.append(f"{vnum}\t{name}\n")
        existing_vnums.add(vnum)

    print(f"Adding {len(imported_proto_lines)} Celestial items to item_proto.txt...")
    with open(ITEM_PROTO_PATH, "a", encoding="latin-1") as f:
        f.writelines(imported_proto_lines)

    with open(ITEM_NAMES_PATH, "a", encoding="latin-1") as f:
        f.writelines(imported_names_lines)

    with open(ITEM_NAMES_TR_PATH, "a", encoding="latin-1") as f:
        f.writelines(imported_tr_names_lines)

    print("Successfully imported Celestial items into server and client conf files!")

if __name__ == "__main__":
    main()
