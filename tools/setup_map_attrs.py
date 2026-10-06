import os
import shutil

SERVER_MAP = "c:/Users/Ceyhun/Desktop/M2DEV/m2dev-server/share/locale/english/map"

# 1. Zombie Tower setup
zt_dir = os.path.join(SERVER_MAP, "metin2_map_zombietower")
dt_dir = os.path.join(SERVER_MAP, "metin2_map_deviltower1")

# Copy server_attr and Town.txt from deviltower1 (identical 3x3 geometry and base coordinates)
shutil.copy2(os.path.join(dt_dir, "server_attr"), os.path.join(zt_dir, "server_attr"))
shutil.copy2(os.path.join(dt_dir, "Town.txt"), os.path.join(zt_dir, "Town.txt"))
if not os.path.exists(os.path.join(zt_dir, "Setting.txt")):
    shutil.copy2(os.path.join(zt_dir, "setting.txt"), os.path.join(zt_dir, "Setting.txt"))

print("Zombie Tower server_attr and Town.txt configured!")

# 2. 140 Farm Map setup
farm_dir = os.path.join(SERVER_MAP, "hightlevel_farm_map")
# Copy 3x3 server_attr from metin2_map_t1 (3x3 open terrain)
t1_dir = os.path.join(SERVER_MAP, "metin2_map_t1")
shutil.copy2(os.path.join(t1_dir, "server_attr"), os.path.join(farm_dir, "server_attr"))
with open(os.path.join(farm_dir, "Town.txt"), "w") as f:
    f.write("150 150\n")
if not os.path.exists(os.path.join(farm_dir, "Setting.txt")):
    shutil.copy2(os.path.join(farm_dir, "setting.txt"), os.path.join(farm_dir, "Setting.txt"))
if not os.path.exists(os.path.join(farm_dir, "regen.txt")):
    with open(os.path.join(farm_dir, "regen.txt"), "w") as f:
        f.write("// regen for 140 farm map\n")

print("140 Farm Map server_attr and Town.txt configured!")
