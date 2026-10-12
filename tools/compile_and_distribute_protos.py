import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONF_DIR = ROOT / "m2dev-server/share/conf"
DUMP_DIR = ROOT / "m2dev-client-src/build/bin/Release"
DUMP_EXE = DUMP_DIR / "DumpProto.exe"
CLIENT_LOCALE = ROOT / "m2dev-client/assets/locale/locale"
SUPPORTED_LOCALES = ("en", "tr")

def main():
    print("[*] Copying conf txt files to DumpProto folder...")
    for f in CONF_DIR.glob("item_proto*.txt"):
        shutil.copy2(f, DUMP_DIR / f.name)
    for f in (CONF_DIR / name for name in ("item_names.txt", "item_names_en.txt", "item_names_tr.txt")):
        if not f.is_file():
            continue
        shutil.copy2(f, DUMP_DIR / f.name)
    for f in CONF_DIR.glob("mob_proto*.txt"):
        shutil.copy2(f, DUMP_DIR / f.name)
    for f in (CONF_DIR / name for name in ("mob_names.txt", "mob_names_en.txt", "mob_names_tr.txt")):
        if not f.is_file():
            continue
        shutil.copy2(f, DUMP_DIR / f.name)

    print("[*] Running DumpProto.exe...")
    res = subprocess.run([str(DUMP_EXE)], cwd=str(DUMP_DIR), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"DumpProto finished with return code {res.returncode}")
    res.check_returncode()

    print("[*] Distributing compiled protos to client locale...")
    # Copy main non-localized item_proto/mob_proto to en/tr
    for loc in SUPPORTED_LOCALES:
        loc_dir = CLIENT_LOCALE / loc
        loc_dir.mkdir(parents=True, exist_ok=True)
        dump_loc_dir = DUMP_DIR / "locale" / loc
        if dump_loc_dir.exists():
            for proto in dump_loc_dir.glob("*_proto"):
                shutil.copy2(proto, loc_dir / proto.name)
                print(f"  Copied {proto.name} to {loc_dir}")
        else:
            # Copy default
            for proto in DUMP_DIR.glob("*_proto"):
                shutil.copy2(proto, loc_dir / proto.name)
                print(f"  Copied default {proto.name} to {loc_dir}")

    print("[+] Successfully compiled and distributed all item/mob protos!")

if __name__ == "__main__":
    main()
