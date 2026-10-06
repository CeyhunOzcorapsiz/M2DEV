import os

ITEM_PROTO = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\conf\item_proto.txt"

# Stone definitions: (vnum, name, wear_flag, apply_type, val_pct)
STONES_5 = [
    (28530, "Stone of Penetration+5", "WEAR_WEAPON", "APPLY_PENETRATE_PCT", 15),
    (28531, "Stone of Deathblow+5", "WEAR_WEAPON", "APPLY_CRITICAL_PCT", 15),
    (28532, "Stone of Cooldown+5", "WEAR_WEAPON", "APPLY_CAST_SPEED", 35),
    (28533, "Stone against Warriors+5", "WEAR_WEAPON", "APPLY_ATTBONUS_WARRIOR", 35),
    (28534, "Stone against Ninjas+5", "WEAR_WEAPON", "APPLY_ATTBONUS_ASSASSIN", 35),
    (28535, "Stone against Suras+5", "WEAR_WEAPON", "APPLY_ATTBONUS_SURA", 35),
    (28536, "Stone against Shamans+5", "WEAR_WEAPON", "APPLY_ATTBONUS_SHAMAN", 35),
    (28537, "Stone of Monsters+5", "WEAR_WEAPON", "APPLY_ATTBONUS_MONSTER", 15),
    (28538, "Stone of Evasion+5", "WEAR_BODY", "APPLY_BLOCK", 15),
    (28539, "Stone of Ducking+5", "WEAR_BODY", "APPLY_DODGE", 15),
    (28540, "Stone of Magic+5", "WEAR_BODY", "APPLY_MAX_SP", 500),
    (28541, "Stone of Vitality+5", "WEAR_BODY", "APPLY_MAX_HP", 1500),
    (28542, "Stone of Defence+5", "WEAR_BODY", "APPLY_DEF_GRADE_BONUS", 50),
    (28543, "Stone of Haste+5", "WEAR_BODY", "APPLY_MOV_SPEED", 40),
]

STONES_6 = [
    (28600, "Stone of Penetration+6", "WEAR_WEAPON", "APPLY_PENETRATE_PCT", 20),
    (28601, "Stone of Deathblow+6", "WEAR_WEAPON", "APPLY_CRITICAL_PCT", 20),
    (28602, "Stone of Cooldown+6", "WEAR_WEAPON", "APPLY_CAST_SPEED", 50),
    (28603, "Stone against Warriors+6", "WEAR_WEAPON", "APPLY_ATTBONUS_WARRIOR", 50),
    (28604, "Stone against Ninjas+6", "WEAR_WEAPON", "APPLY_ATTBONUS_ASSASSIN", 50),
    (28605, "Stone against Suras+6", "WEAR_WEAPON", "APPLY_ATTBONUS_SURA", 50),
    (28606, "Stone against Shamans+6", "WEAR_WEAPON", "APPLY_ATTBONUS_SHAMAN", 50),
    (28607, "Stone of Monsters+6", "WEAR_WEAPON", "APPLY_ATTBONUS_MONSTER", 25),
    (28608, "Stone of Evasion+6", "WEAR_BODY", "APPLY_BLOCK", 20),
    (28609, "Stone of Ducking+6", "WEAR_BODY", "APPLY_DODGE", 20),
    (28610, "Stone of Magic+6", "WEAR_BODY", "APPLY_MAX_SP", 1000),
    (28611, "Stone of Vitality+6", "WEAR_BODY", "APPLY_MAX_HP", 3000),
    (28612, "Stone of Defence+6", "WEAR_BODY", "APPLY_DEF_GRADE_BONUS", 100),
    (28613, "Stone of Haste+6", "WEAR_BODY", "APPLY_MOV_SPEED", 60),
]

def format_stone_line(vnum, name, wear, apply, val, next_vnum=0):
    return (
        f"{vnum}\t{name}\tITEM_METIN\tMETIN_NORMAL\t1\tNONE\tNONE\t{wear}\tNONE\t"
        f"100000\t100000\t{next_vnum}\t{501 if next_vnum else 0}\t0\tLIMIT_NONE\t0\tLIMIT_NONE\t0\t"
        f"{apply}\t{val}\tAPPLY_NONE\t0\tAPPLY_NONE\t0\t"
        f"0\t0\t0\t0\t0\t{val}\t0\t0\t0\n"
    )

def main():
    with open(ITEM_PROTO, "r", encoding="latin-1") as f:
        lines = f.readlines()

    stone_map = {}
    for i, s in enumerate(STONES_5):
        next_vnum = STONES_6[i][0]
        stone_map[s[0]] = format_stone_line(s[0], s[1], s[2], s[3], s[4], next_vnum)

    for s in STONES_6:
        stone_map[s[0]] = format_stone_line(s[0], s[1], s[2], s[3], s[4], 0)

    new_lines = []
    updated = 0
    for line in lines:
        parts = line.split("\t")
        if parts and parts[0].isdigit():
            v = int(parts[0])
            if v in stone_map:
                new_lines.append(stone_map[v])
                updated += 1
                continue
        new_lines.append(line)

    with open(ITEM_PROTO, "w", encoding="latin-1") as f:
        f.writelines(new_lines)

    print(f"Successfully activated {updated} Celestial +5 and +6 stones in item_proto.txt!")

if __name__ == "__main__":
    main()
