import os
import shutil
from pathlib import Path

EXTRACTED = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\Celestial_extracted")
CLIENT_ASSETS = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client\assets")

def copy_assets():
    weapon_dest = CLIENT_ASSETS / "item" / "ymir work" / "item" / "weapon"
    weapon_dest.mkdir(parents=True, exist_ok=True)

    icon_dest = CLIENT_ASSETS / "icon" / "icon" / "item"
    icon_dest.mkdir(parents=True, exist_ok=True)

    copied_weapons = 0
    copied_icons = 0

    print("[*] Copying weapon models and textures...")
    for root, dirs, files in os.walk(EXTRACTED):
        rpath = Path(root)
        # Check if weapon folder
        if "weapon" in rpath.parts and "item" in rpath.parts:
            for f in files:
                if f.lower().endswith(('.gr2', '.dds', '.msa')):
                    src_f = rpath / f
                    dst_f = weapon_dest / f
                    if not dst_f.exists():
                        shutil.copy2(src_f, dst_f)
                        copied_weapons += 1

        # Check if icon/item folder
        if "icon" in rpath.parts and "item" in rpath.parts:
            for f in files:
                if f.lower().endswith(('.tga', '.sub')):
                    src_f = rpath / f
                    dst_f = icon_dest / f
                    if not dst_f.exists():
                        shutil.copy2(src_f, dst_f)
                        copied_icons += 1

    print(f"[+] Successfully copied {copied_weapons} weapon assets to {weapon_dest}")
    print(f"[+] Successfully copied {copied_icons} icon assets to {icon_dest}")

if __name__ == "__main__":
    copy_assets()
