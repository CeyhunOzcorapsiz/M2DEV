import os
import subprocess
from pathlib import Path

UNPACKER = r"c:\Users\Ceyhun\Desktop\M2DEV\tools\epk_unpacker\EpkUnpacker.exe"
PACK_DIR = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\Celestial\pack")
OUT_DIR = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\Celestial_extracted")

TARGET_PACKS = [
    "cw_weapon",
    "cw_stone",
    "cw_wave",
    "hw",
    "cewo",
    "cw20",
    "cw_mounts",
    "indoorzombietower",
    "Outdoor140Map",
    "OutdoorBigboss",
    "metin2_map_naga",
    "metin2_patch_5th_armor",
    "patch1",
    "patch2",
    "locale_en"
]

# Add all patch_cw1 to patch_cw20
for i in range(1, 21):
    TARGET_PACKS.append(f"patch_cw{i}")

def main():
    print(f"Total packs to extract: {len(TARGET_PACKS)}")
    for pack_name in TARGET_PACKS:
        eix = PACK_DIR / f"{pack_name}.eix"
        epk = PACK_DIR / f"{pack_name}.epk"
        if not eix.exists() or not epk.exists():
            print(f"[!] Skipping {pack_name}, not found.")
            continue
        dest = OUT_DIR / pack_name
        dest.mkdir(parents=True, exist_ok=True)
        print(f"[*] Extracting {pack_name} -> {dest}...")
        res = subprocess.run([UNPACKER, str(PACK_DIR / pack_name), str(dest)], capture_output=True, text=True)
        print(res.stdout.strip())
        if res.returncode != 0:
            print(f"[-] Error: {res.stderr.strip()}")

if __name__ == "__main__":
    main()
