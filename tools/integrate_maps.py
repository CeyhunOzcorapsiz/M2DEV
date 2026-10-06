import os
import shutil

CELESTIAL_EXTRACTED = "c:/Users/Ceyhun/Desktop/M2DEV/Celestial_extracted"
SERVER_MAP = "c:/Users/Ceyhun/Desktop/M2DEV/m2dev-server/share/locale/english/map"
CLIENT_ASSETS = "c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets"

print("--- 1. Copying Zombie Tower Map ---")
src_zt = os.path.join(CELESTIAL_EXTRACTED, "indoorzombietower", "metin2_map_zombietower")
dest_zt_server = os.path.join(SERVER_MAP, "metin2_map_zombietower")
dest_zt_client = os.path.join(CLIENT_ASSETS, "indoorzombietower", "metin2_map_zombietower")

if os.path.exists(src_zt):
    shutil.copytree(src_zt, dest_zt_server, dirs_exist_ok=True)
    shutil.copytree(src_zt, dest_zt_client, dirs_exist_ok=True)
    print("Copied metin2_map_zombietower to server and client!")

print("\n--- 2. Copying 140 High-Level Farm Map ---")
src_farm = os.path.join(CELESTIAL_EXTRACTED, "Outdoor140Map", "hightlevel_farm_map")
dest_farm_server = os.path.join(SERVER_MAP, "hightlevel_farm_map")
dest_farm_client = os.path.join(CLIENT_ASSETS, "Outdoor140Map", "hightlevel_farm_map")

if os.path.exists(src_farm):
    shutil.copytree(src_farm, dest_farm_server, dirs_exist_ok=True)
    shutil.copytree(src_farm, dest_farm_client, dirs_exist_ok=True)
    print("Copied hightlevel_farm_map to server and client!")

print("\n--- 3. Copying Texturesets & Environment ---")
# cryprime textureset
src_cry_txt = os.path.join(CELESTIAL_EXTRACTED, "Outdoor140Map", "textureset", "cryprime.txt")
dest_cry_txt = os.path.join(CLIENT_ASSETS, "textureset", "textureset", "cryprime.txt")
if os.path.exists(src_cry_txt):
    os.makedirs(os.path.dirname(dest_cry_txt), exist_ok=True)
    shutil.copy2(src_cry_txt, dest_cry_txt)
    print("Copied cryprime.txt to textureset!")

# cryprime msenv
src_msenv = os.path.join(CELESTIAL_EXTRACTED, "Outdoor140Map", "ymir work", "environment", "cryprime.msenv")
dest_msenv = os.path.join(CLIENT_ASSETS, "ETC", "ymir work", "environment", "cryprime.msenv")
if os.path.exists(src_msenv):
    os.makedirs(os.path.dirname(dest_msenv), exist_ok=True)
    shutil.copy2(src_msenv, dest_msenv)
    print("Copied cryprime.msenv to ETC!")

# terrainmaps cryprime
src_tm = os.path.join(CELESTIAL_EXTRACTED, "Outdoor140Map", "ymir work", "terrainmaps", "cryprime")
dest_tm = os.path.join(CLIENT_ASSETS, "Terrain", "ymir work", "terrainmaps", "cryprime")
if os.path.exists(src_tm):
    shutil.copytree(src_tm, dest_tm, dirs_exist_ok=True)
    print("Copied terrainmaps cryprime to Terrain!")

print("\n--- 4. Updating server map/index ---")
index_path = os.path.join(SERVER_MAP, "index")
with open(index_path, "r", encoding="latin-1") as f:
    idx_content = f.read()

lines_to_add = []
if "metin2_map_zombietower" not in idx_content:
    lines_to_add.append("360 metin2_map_zombietower")
if "hightlevel_farm_map" not in idx_content:
    lines_to_add.append("361 hightlevel_farm_map")

if lines_to_add:
    if not idx_content.endswith("\n"):
        idx_content += "\n"
    idx_content += "\n".join(lines_to_add) + "\n"
    with open(index_path, "w", encoding="latin-1") as f:
        f.write(idx_content)
    print(f"Added to map/index: {lines_to_add}")
else:
    print("map/index already has new maps.")

print("\n--- 5. Updating channel1 CONFIG MAP_ALLOW ---")
config_path = "c:/Users/Ceyhun/Desktop/M2DEV/m2dev-server/channels/channel1/core1/CONFIG"
with open(config_path, "r", encoding="latin-1") as f:
    cfg_content = f.read()

if "360" not in cfg_content:
    import re
    cfg_content = re.sub(r"(MAP_ALLOW:\s+[^\r\n]+)", r"\1 360 361", cfg_content)
    with open(config_path, "w", encoding="latin-1") as f:
        f.write(cfg_content)
    print("Added 360 and 361 to channel1 MAP_ALLOW!")
else:
    print("channel1 MAP_ALLOW already contains 360/361.")

print("\n--- 6. Updating client atlasinfo.txt ---")
locales = ["en", "tr", "de"]
atlas_lines = [
    "metin2_map_zombietower\t666600\t0\t3\t3",
    "hightlevel_farm_map\t0\t230400\t3\t3"
]

for loc in locales:
    atlas_path = os.path.join(CLIENT_ASSETS, "locale", "locale", loc, "atlasinfo.txt")
    if os.path.exists(atlas_path):
        with open(atlas_path, "r", encoding="latin-1") as f:
            atlas_content = f.read()
        
        to_append = []
        for line in atlas_lines:
            map_name = line.split("\t")[0]
            if map_name not in atlas_content:
                to_append.append(line)
        
        if to_append:
            if not atlas_content.endswith("\n"):
                atlas_content += "\n"
            atlas_content += "\n".join(to_append) + "\n"
            with open(atlas_path, "w", encoding="latin-1") as f:
                f.write(atlas_content)
            print(f"Updated atlasinfo.txt for {loc} with {len(to_append)} entries!")
        else:
            print(f"atlasinfo.txt for {loc} already up to date.")
