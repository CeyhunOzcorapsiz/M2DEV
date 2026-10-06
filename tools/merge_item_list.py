import os
from pathlib import Path

CLIENT_ITEM_LIST = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client\assets\locale\locale\common\item_list.txt")
CELESTIAL_ITEM_LIST = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\Celestial_extracted\locale_de\locale\de\item_list.txt")

def merge():
    client_vnums = set()
    with open(CLIENT_ITEM_LIST, "r", encoding="latin-1", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if parts and parts[0].isdigit():
                client_vnums.add(int(parts[0]))

    print(f"Existing client items: {len(client_vnums)}")

    added = 0
    new_lines = []
    with open(CELESTIAL_ITEM_LIST, "r", encoding="latin-1", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if parts and parts[0].isdigit():
                vnum = int(parts[0])
                if vnum not in client_vnums:
                    # Clean line to ensure standard tabs
                    clean_line = "\t".join(parts) + "\n"
                    new_lines.append(clean_line)
                    client_vnums.add(vnum)
                    added += 1

    print(f"Adding {added} Celestial items to item_list.txt...")
    with open(CLIENT_ITEM_LIST, "a", encoding="latin-1", errors="ignore") as f:
        f.writelines(new_lines)

    print(f"Successfully merged! Total items now: {len(client_vnums)}")

if __name__ == "__main__":
    merge()
