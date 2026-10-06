import os
import shutil
import re

CELESTIAL_EXTRACTED = "c:/Users/Ceyhun/Desktop/M2DEV/Celestial_extracted"
CLIENT_ASSETS = "c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets"

print("--- 1. Copying 5th, 6th, and 7th Armor 3D models and textures ---")
# Sources
sources = [
    os.path.join(CELESTIAL_EXTRACTED, "metin2_patch_5th_armor", "ymir work"),
    os.path.join(CELESTIAL_EXTRACTED, "patch_cw15", "ymir work"),
    os.path.join(CELESTIAL_EXTRACTED, "patch_cw20", "ymir work")
]

for src_base in sources:
    for pc_dir in ["pc", "pc2"]:
        src_pc = os.path.join(src_base, pc_dir)
        if not os.path.exists(src_pc):
            continue
        dest_pc = os.path.join(CLIENT_ASSETS, "PC" if pc_dir == "pc" else "pc2", "ymir work", pc_dir)
        os.makedirs(dest_pc, exist_ok=True)
        
        for root, dirs, files in os.walk(src_pc):
            rel = os.path.relpath(root, src_pc)
            target_sub = os.path.join(dest_pc, rel)
            os.makedirs(target_sub, exist_ok=True)
            for f in files:
                if any(x in f.lower() for x in ["_5_1", "_6_1", "_6_2", "_7_1", "_7_2", "black", "blue", "red", "white"]):
                    s_file = os.path.join(root, f)
                    d_file = os.path.join(target_sub, f)
                    shutil.copy2(s_file, d_file)
                    print(f"Copied {f} -> {d_file}")

print("\n--- 2. Updating MSM files with Celestial ShapeData ---")
msm_updates = {
    "warrior": [
        (20020, "warrior_5_1.GR2", "warrior_5_1.dds", "warrior_5_1_black.dds", "d:/ymir Work/pc/warrior/"),
        (20021, "warrior_5_1.GR2", "warrior_5_1.dds", "warrior_5_1_blue.dds", "d:/ymir Work/pc/warrior/"),
        (20022, "warrior_5_1.GR2", "warrior_5_1.dds", "warrior_5_1_red.dds", "d:/ymir Work/pc/warrior/"),
        (20023, "warrior_5_1.GR2", "warrior_5_1.dds", "warrior_5_1_white.dds", "d:/ymir Work/pc/warrior/"),
        (20040, "warrior_6_1.GR2", "warrior_6_1.dds", "warrior_6_1.dds", "d:/ymir Work/pc/warrior/"),
        (21030, "warrior_6_1.GR2", "warrior_6_1.dds", "warrior_6_2.dds", "d:/ymir Work/pc/warrior/"),
        (20050, "warrior_7_1.GR2", "warrior_7_1.dds", "warrior_7_1.dds", "d:/ymir Work/pc/warrior/"),
        (21040, "warrior_7_1.GR2", "warrior_7_1.dds", "warrior_7_2.dds", "d:/ymir Work/pc/warrior/")
    ],
    "assassin": [
        (20020, "assassin_5_1.GR2", "assassin_5_1.dds", "assassin_5_1_black.dds", "d:/ymir Work/pc2/assassin/"),
        (20021, "assassin_5_1.GR2", "assassin_5_1.dds", "assassin_5_1_blue.dds", "d:/ymir Work/pc2/assassin/"),
        (20022, "assassin_5_1.GR2", "assassin_5_1.dds", "assassin_5_1_red.dds", "d:/ymir Work/pc2/assassin/"),
        (20023, "assassin_5_1.GR2", "assassin_5_1.dds", "assassin_5_1_white.dds", "d:/ymir Work/pc2/assassin/"),
        (20290, "assassin_6_1.GR2", "assassin_6_1.dds", "assassin_6_1.dds", "d:/ymir Work/pc2/assassin/"),
        (21280, "assassin_6_1.GR2", "assassin_6_1.dds", "assassin_6_2.dds", "d:/ymir Work/pc2/assassin/"),
        (20050, "assassin_7_1.GR2", "assassin_7_1.dds", "assassin_7_1.dds", "d:/ymir Work/pc2/assassin/"),
        (21040, "assassin_7_1.GR2", "assassin_7_1.dds", "assassin_7_2.dds", "d:/ymir Work/pc2/assassin/")
    ],
    "sura": [
        (20020, "sura_5_1.GR2", "sura_5_1.dds", "sura_5_1_black.dds", "d:/ymir Work/pc/sura/"),
        (20021, "sura_5_1.GR2", "sura_5_1.dds", "sura_5_1_blue.dds", "d:/ymir Work/pc/sura/"),
        (20022, "sura_5_1.GR2", "sura_5_1.dds", "sura_5_1_red.dds", "d:/ymir Work/pc/sura/"),
        (20023, "sura_5_1.GR2", "sura_5_1.dds", "sura_5_1_white.dds", "d:/ymir Work/pc/sura/"),
        (20540, "sura_6_1.GR2", "sura_6_1.dds", "sura_6_1.dds", "d:/ymir Work/pc/sura/"),
        (21530, "sura_6_1.GR2", "sura_6_1.dds", "sura_6_2.dds", "d:/ymir Work/pc/sura/"),
        (20050, "sura_7_1.GR2", "sura_7_1.dds", "sura_7_1.dds", "d:/ymir Work/pc/sura/"),
        (21040, "sura_7_1.GR2", "sura_7_1.dds", "sura_7_2.dds", "d:/ymir Work/pc/sura/")
    ],
    "shaman": [
        (20020, "shaman_5_1.GR2", "shaman_5_1.dds", "shaman_5_1_black.dds", "d:/ymir Work/pc2/shaman/"),
        (20021, "shaman_5_1.GR2", "shaman_5_1.dds", "shaman_5_1_blue.dds", "d:/ymir Work/pc2/shaman/"),
        (20022, "shaman_5_1.GR2", "shaman_5_1.dds", "shaman_5_1_red.dds", "d:/ymir Work/pc2/shaman/"),
        (20023, "shaman_5_1.GR2", "shaman_5_1.dds", "shaman_5_1_white.dds", "d:/ymir Work/pc2/shaman/"),
        (20790, "shaman_6_1.GR2", "shaman_6_1.dds", "shaman_6_1.dds", "d:/ymir Work/pc2/shaman/"),
        (21780, "shaman_6_1.GR2", "shaman_6_1.dds", "shaman_6_2.dds", "d:/ymir Work/pc2/shaman/"),
        (20050, "shaman_7_1.GR2", "shaman_7_1.dds", "shaman_7_1.dds", "d:/ymir Work/pc2/shaman/"),
        (21040, "shaman_7_1.GR2", "shaman_7_1.dds", "shaman_7_2.dds", "d:/ymir Work/pc2/shaman/")
    ]
}

for cls, shapes in msm_updates.items():
    for g in ["m", "w"]:
        msm_path = os.path.join(CLIENT_ASSETS, "root", "msm", f"{cls}_{g}.msm")
        if not os.path.exists(msm_path):
            continue
        
        with open(msm_path, "r", encoding="latin-1", errors="replace") as f:
            content = f.read()

        # Find ShapeDataCount
        sd_count_match = re.search(r"ShapeDataCount\s+(\d+)", content)
        if not sd_count_match:
            continue
        current_count = int(sd_count_match.group(1))

        # Check existing ShapeIndices
        existing_indices = set(int(x) for x in re.findall(r"ShapeIndex\s+(\d+)", content))

        new_blocks = []
        for idx, model, src_skin, tgt_skin, spec_path in shapes:
            if idx in existing_indices:
                continue
            
            block = f"""\tGroup ShapeData{current_count}
\t{{
\t\tSpecialPath\t\t\t"{spec_path}"
\t\tShapeIndex\t\t\t{idx}
\t\tModel\t\t\t\t"{model}"
\t\tSourceSkin\t\t\t"{src_skin}"
\t\tTargetSkin\t\t\t"{tgt_skin}"
\t}}
"""
            new_blocks.append(block)
            current_count += 1
            existing_indices.add(idx)

        if new_blocks:
            # Update ShapeDataCount
            content = re.sub(r"ShapeDataCount\s+\d+", f"ShapeDataCount\t\t\t{current_count}", content, count=1)
            # Insert before Group AttachingData
            insert_pos = content.find("Group AttachingData")
            if insert_pos != -1:
                content = content[:insert_pos] + "\n".join(new_blocks) + "\n" + content[insert_pos:]
            else:
                content += "\n" + "\n".join(new_blocks)

            with open(msm_path, "w", encoding="latin-1") as f:
                f.write(content)
            print(f"Updated {cls}_{g}.msm with {len(new_blocks)} new shapes! New ShapeDataCount: {current_count}")
        else:
            print(f"{cls}_{g}.msm already up to date.")
