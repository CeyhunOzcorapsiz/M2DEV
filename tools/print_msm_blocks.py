import os
import re

classes = ['warrior', 'assassin', 'sura', 'shaman']

for cls in classes:
    fname = f"{cls}_m.msm"
    path = os.path.join("c:/Users/Ceyhun/Desktop/M2DEV/Celestial_extracted/cewo", fname)
    with open(path, "r", encoding="latin-1", errors="replace") as f:
        content = f.read()
    
    matches = re.findall(r"(Group ShapeData\d+\s*\{[^}]+\})", content)
    print(f"=== {cls.upper()} ===")
    for block in matches:
        idx_m = re.search(r"ShapeIndex\s+(\d+)", block)
        if idx_m:
            idx = int(idx_m.group(1))
            if idx in [20020, 20021, 20022, 20023, 20040, 20050, 21030, 21040, 20290, 21280, 20540, 21530, 20790, 21780]:
                print(block.strip())
                print()
