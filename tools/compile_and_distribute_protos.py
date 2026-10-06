import os
import shutil
import subprocess
from pathlib import Path

CONF_DIR = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\conf")
DUMP_DIR = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client-src\build\bin\Release")
DUMP_EXE = DUMP_DIR / "DumpProto.exe"
CLIENT_LOCALE = Path(r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client\assets\locale\locale")

def main():
    print("[*] Copying conf txt files to DumpProto folder...")
    for f in CONF_DIR.glob("item_proto*.txt"):
        shutil.copy2(f, DUMP_DIR / f.name)
    for f in CONF_DIR.glob("item_names*.txt"):
        shutil.copy2(f, DUMP_DIR / f.name)
    for f in CONF_DIR.glob("mob_proto*.txt"):
        shutil.copy2(f, DUMP_DIR / f.name)
    for f in CONF_DIR.glob("mob_names*.txt"):
        shutil.copy2(f, DUMP_DIR / f.name)

    print("[*] Running DumpProto.exe...")
    res = subprocess.run([str(DUMP_EXE)], cwd=str(DUMP_DIR), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"DumpProto finished with return code {res.returncode}")

    print("[*] Distributing compiled protos to client locale...")
    # Copy main non-localized item_proto/mob_proto to en/tr
    for loc in ["en", "tr", "de"]:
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

    # Also copy all other languages in DUMP_DIR/locale
    dump_loc_root = DUMP_DIR / "locale"
    if dump_loc_root.exists():
        for sub in dump_loc_root.iterdir():
            if sub.is_dir():
                target_sub = CLIENT_LOCALE / sub.name
                target_sub.mkdir(parents=True, exist_ok=True)
                for proto in sub.glob("*_proto"):
                    shutil.copy2(proto, target_sub / proto.name)

    print("[+] Successfully compiled and distributed all item/mob protos!")

if __name__ == "__main__":
    main()
