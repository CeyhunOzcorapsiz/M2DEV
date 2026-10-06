import os

CONF_DIR = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\conf"
LOCALE_DIR = r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\locale\english"

def add_items():
    item_proto = os.path.join(CONF_DIR, "item_proto.txt")
    item_names = os.path.join(CONF_DIR, "item_names.txt")
    item_names_tr = os.path.join(CONF_DIR, "item_names_tr.txt")

    with open(item_proto, "r", encoding="latin-1") as f:
        proto_content = f.read()

    new_items_proto = [
        "51080\tMavi Olum Sandigi\tITEM_GIFTBOX\t0\t1\tNONE\tITEM_TUNABLE\tNONE\tNONE\t0\t0\t0\t0\t0\tLIMIT_NONE\t0\tLIMIT_NONE\t0\tAPPLY_NONE\t0\tAPPLY_NONE\t0\tAPPLY_NONE\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\n",
        "51081\tZombi Krali Sandigi\tITEM_GIFTBOX\t0\t1\tNONE\tITEM_TUNABLE\tNONE\tNONE\t0\t0\t0\t0\t0\tLIMIT_NONE\t0\tLIMIT_NONE\t0\tAPPLY_NONE\t0\tAPPLY_NONE\t0\tAPPLY_NONE\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\n",
        "85119\tZombi Kani\tITEM_MATERIAL\t0\t1\tNONE\tITEM_TUNABLE\tNONE\tNONE\t10000\t10000\t0\t0\t0\tLIMIT_NONE\t0\tLIMIT_NONE\t0\tAPPLY_NONE\t0\tAPPLY_NONE\t0\tAPPLY_NONE\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\n",
    ]

    new_names = [
        "51080\tMavi Olum Sandigi\n",
        "51081\tZombi Krali Sandigi\n",
        "85119\tZombi Kani\n",
    ]

    added = 0
    with open(item_proto, "a", encoding="latin-1") as f:
        for line in new_items_proto:
            vnum = line.split("\t")[0]
            if vnum not in proto_content:
                f.write(line)
                added += 1

    with open(item_names, "a", encoding="latin-1") as f:
        for name_line in new_names:
            f.write(name_line)

    with open(item_names_tr, "a", encoding="latin-1") as f:
        for name_line in new_names:
            f.write(name_line)

    print(f"[+] Added {added} items to item_proto.txt and names.")

def add_chest_group():
    spec_path = os.path.join(LOCALE_DIR, "special_item_group.txt")
    with open(spec_path, "r", encoding="latin-1") as f:
        content = f.read()

    chest_def = """
Group	Zombie_King_Chest
{
	Vnum	51081
	Type	Pct
	1	819	1	5
	2	2509	1	5
	3	3209	1	5
	4	3239	1	5
	5	9509	1	5
	6	9549	1	5
	7	11971	1	2
	8	11972	1	2
	9	11973	1	2
	10	11974	1	2
	11	28530	1	10
	12	28534	1	10
	13	28600	1	8
	14	28601	1	8
	15	28602	1	8
	16	85119	3	25
	17	27992	2	20
	18	27993	2	20
	19	27994	2	20
	20	71084	10	30
}
"""
    if "51081" not in content:
        with open(spec_path, "a", encoding="latin-1") as f:
            f.write(chest_def)
        print("[+] Zombie_King_Chest (51081) added to special_item_group.txt")

def update_mob_drops():
    mob_drop_path = os.path.join(LOCALE_DIR, "mob_drop_item.txt")
    with open(mob_drop_path, "r", encoding="latin-1") as f:
        content = f.read()

    # In Azrael group (Mob 2598), check if 51081 already added
    if "51081" not in content:
        target = "Group\tAzrael\n{\n\tLevel_limit\t75\n\tMob\t2598\n\tType\tlimit"
        replacement = target + "\n\t21\t51081\t1\t100\n\t22\t85119\t5\t100\n\t23\t28530\t1\t20\n\t24\t28600\t1\t15"
        if target in content:
            content = content.replace(target, replacement)
            with open(mob_drop_path, "w", encoding="latin-1") as f:
                f.write(content)
            print("[+] Azrael (2598) drop table updated with Zombie King Chest & Blood!")
        else:
            # Try CRLF
            target_crlf = "Group\tAzrael\r\n{\r\n\tLevel_limit\t75\r\n\tMob\t2598\r\n\tType\tlimit"
            replacement_crlf = target_crlf + "\r\n\t21\t51081\t1\t100\r\n\t22\t85119\t5\t100\r\n\t23\t28530\t1\t20\r\n\t24\t28600\t1\t15"
            if target_crlf in content:
                content = content.replace(target_crlf, replacement_crlf)
                with open(mob_drop_path, "w", encoding="latin-1") as f:
                    f.write(content)
                print("[+] Azrael (2598) drop table updated with Zombie King Chest & Blood (CRLF)!")
            else:
                print("[!] Warning: Azrael target block pattern not found.")

if __name__ == "__main__":
    add_items()
    add_chest_group()
    update_mob_drops()
