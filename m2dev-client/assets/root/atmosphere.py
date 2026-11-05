"""Map-specific atmosphere, fog profiles, day-night cycle and biome color grading."""
import app
import background
import constInfo
import systemSetting

# Biome Presets matching CPostProcessManager::EPreset
PRESET_NEUTRAL = 0
PRESET_VIBRANT = 1
PRESET_WARM_DESERT = 2
PRESET_COLD_SNOW = 3
PRESET_DARK_DUNGEON = 4
PRESET_CINEMATIC = 5

# Map profiles: fog distances, weather, and color grading presets
MAP_PROFILES = {
    # Empire starting towns & secondary areas
    "metin2_map_yesimkapi": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 4000.0, "fog_far": 24000.0},
    "metin2_map_a1": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 2500.0, "fog_far": 16000.0},
    "metin2_map_b1": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 2500.0, "fog_far": 16000.0},
    "metin2_map_c1": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 2500.0, "fog_far": 16000.0},
    "metin2_map_a3": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 2200.0, "fog_far": 14000.0},
    "metin2_map_b3": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 2200.0, "fog_far": 14000.0},
    "metin2_map_c3": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 2200.0, "fog_far": 14000.0},

    # Yongbi Desert
    "metin2_map_n_desert_01": {"preset": PRESET_WARM_DESERT, "weather": "none", "fog_near": 1800.0, "fog_far": 13000.0},

    # Mount Sohan (Ice Mountain)
    "map_n_snowm_01": {"preset": PRESET_COLD_SNOW, "weather": "snow", "fog_near": 1500.0, "fog_far": 11000.0},

    # Doyyumhwan (Fireland) & Hwang Temple
    "metin2_map_n_flame_01": {"preset": PRESET_CINEMATIC, "weather": "none", "fog_near": 1800.0, "fog_far": 12000.0},
    "metin2_map_milgyo": {"preset": PRESET_CINEMATIC, "weather": "none", "fog_near": 1600.0, "fog_far": 10000.0},

    # Seungryong Valley
    "map_n_threeway": {"preset": PRESET_VIBRANT, "weather": "none", "fog_near": 2000.0, "fog_far": 14000.0},

    # Dungeons
    "metin2_map_spiderdungeon": {"preset": PRESET_DARK_DUNGEON, "weather": "none", "fog_near": 1200.0, "fog_far": 8000.0},
    "metin2_map_spiderdungeon_02": {"preset": PRESET_DARK_DUNGEON, "weather": "none", "fog_near": 1100.0, "fog_far": 7500.0},
    "metin2_map_spiderdungeon_03": {"preset": PRESET_DARK_DUNGEON, "weather": "none", "fog_near": 1000.0, "fog_far": 7000.0},
    "metin2_map_deviltower1": {"preset": PRESET_DARK_DUNGEON, "weather": "none", "fog_near": 1000.0, "fog_far": 8000.0},
    "metin2_map_skipia_dungeon_01": {"preset": PRESET_COLD_SNOW, "weather": "none", "fog_near": 1200.0, "fog_far": 8500.0},
    "metin2_map_skipia_dungeon_02": {"preset": PRESET_COLD_SNOW, "weather": "none", "fog_near": 1100.0, "fog_far": 8000.0},
}

DEFAULT_PROFILE = {
    "preset": PRESET_VIBRANT,
    "weather": "none",
    "fog_near": 2500.0,
    "fog_far": 15000.0
}

def GetMapAtmosphere(mapName):
    if not mapName:
        return dict(DEFAULT_PROFILE)
    nameLower = mapName.lower().replace("\\", "/")
    for key, profile in MAP_PROFILES.items():
        if key in nameLower:
            return dict(profile)
    return dict(DEFAULT_PROFILE)

def ApplyMapAtmosphere(mapName=""):
    if not mapName and hasattr(background, "GetCurrentMapName"):
        try:
            mapName = background.GetCurrentMapName()
        except:
            mapName = ""

    profile = GetMapAtmosphere(mapName)

    # 1. Weather (Snow/Rain/Clear)
    if hasattr(background, "EnableSnow"):
        try:
            if profile.get("weather") == "snow":
                background.EnableSnow(1)
            else:
                background.EnableSnow(0)
        except:
            pass

    # 2. Day-Night Mode
    mode = 0
    if hasattr(systemSetting, "GetAtmosphereMode"):
        try:
            mode = int(systemSetting.GetAtmosphereMode())
        except:
            mode = 0

    if hasattr(background, "SetEnvironmentData"):
        try:
            if mode == 2: # Force Night
                if hasattr(constInfo, "ENVIRONMENT_NIGHT"):
                    background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
                background.SetEnvironmentData(1)
            elif mode == 1: # Force Day
                background.SetEnvironmentData(0)
            else: # Auto: the server's sky (DayMode), kept across map changes
                if getattr(constInfo, "SERVER_DAY_MODE", "light") == "dark":
                    if hasattr(constInfo, "ENVIRONMENT_NIGHT"):
                        background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
                    background.SetEnvironmentData(1)
                else:
                    background.SetEnvironmentData(0)
        except:
            pass

    # 3. Post-Process Color Preset
    targetPreset = profile.get("preset", PRESET_VIBRANT)
    if hasattr(app, "SetColorPreset"):
        try:
            app.SetColorPreset(targetPreset)
        except:
            pass

    return profile
