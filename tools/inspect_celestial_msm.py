import os
import re

classes = ['warrior', 'assassin', 'sura', 'shaman']
genders = ['m', 'w']

for cls in classes:
    for g in genders:
        fname = f"{cls}_{g}.msm"
        path = os.path.join("c:/Users/Ceyhun/Desktop/M2DEV/Celestial_extracted/cewo", fname)
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="latin-1", errors="replace") as f:
            content = f.read()
        
        matches = re.findall(r"(Group ShapeData\d+\s*\{[^}]+\})", content)
        custom_shapes = []
        for block in matches:
            idx_m = re.search(r"ShapeIndex\s+(\d+)", block)
            if idx_m:
                idx = int(idx_m.group(1))
                if idx in [20020, 20021, 20022, 20023, 20040, 20050, 21030, 21040] or (20000 <= idx <= 22000):
                    custom_shapes.append((idx, block))
        print(f"{fname}: found {len(custom_shapes)} custom shapes: {[s[0] for s in custom_shapes]}")
