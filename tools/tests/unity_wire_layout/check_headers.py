"""Compare C# literal protocol IDs with the production C++ unified header map."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[3]
cpp = (root / "m2dev-server-src/src/common/packet_headers.h").read_text(encoding="utf-8")
for direction in ("CG", "GC"):
    source = (root / f"rokin2-unity/Assets/Scripts/Protocol/{direction}Headers.cs").read_text(encoding="utf-8")
    namespace = cpp.split(f"namespace {direction}", 1)[1].split("}", 1)[0]
    ids = dict(re.findall(r"constexpr\s+uint16_t\s+(\w+)\s*=\s*(0x[0-9A-Fa-f]+)", namespace))
    normalized = {k.replace("_", ""): int(v, 16) for k, v in ids.items()}
    for name, value in re.findall(r"public const ushort\s+(\w+)\s*=\s*(0x[0-9A-Fa-f]+)", source):
        key = name.upper().replace("_", "")
        if key not in normalized:
            modern={'MaterialStorage':'material_storage.h','AccountStorage':'account_storage.h',
                    'Mailbox':'mailbox.h','InventorySort':'inventory_sort.h','Achievements':'achievements.h',
                    'MarketHistory':'market_history.h','DungeonFlow':'dungeon_flow.h'}
            assert name in modern, f"No production mapping for {direction}.{name}"
            common=(root/'m2dev-server-src/src/common'/modern[name]).read_text(encoding='utf-8')
            match=re.search(rf'\b{direction}Header\s*=\s*(0x[0-9A-Fa-f]+)',common)
            assert match, (direction,name)
            normalized[key]=int(match[1],16)
        assert int(value, 16) == normalized[key], f"Header mismatch: {direction}.{name}"
    seal_source = (root / "rokin2-unity/Assets/Scripts/Protocol/SealPackets.cs").read_text(encoding="utf-8")
    seal_cpp = (root / "m2dev-server-src/src/common/seal_vault.h").read_text(encoding="utf-8")
    cs_id = int(re.search(rf"{direction}Header\s*=\s*(0x\w+)", seal_source)[1], 16)
    cpp_id = int(re.search(rf"{direction}Header\s*=\s*(0x\w+)", seal_cpp)[1], 16)
    assert cs_id == cpp_id
    assert re.search(rf"SealVault\s*=\s*SealVaultConstants\.{direction}Header", source)
print("C#/production C++ header IDs and SealVault aliases match")

emblem = (root / 'm2dev-server-src/src/common/emblem_packets.h').read_text(encoding='utf-8')
for direction, alias, cs_name, cpp_name in (
        ('CG', 'EmblemInput', 'EmblemInputHeader', 'CGInput'),
        ('GC', 'EmblemState', 'EmblemStateHeader', 'GCState')):
    cs_id = int(re.search(rf'\b{cs_name}\s*=\s*(0x\w+)', seal_source)[1], 16)
    cpp_id = int(re.search(rf'\b{cpp_name}\s*=\s*(0x\w+)', emblem)[1], 16)
    assert cs_id == cpp_id, alias
    source = (root / f'rokin2-unity/Assets/Scripts/Protocol/{direction}Headers.cs').read_text(encoding='utf-8')
    assert re.search(rf'\b{alias}\s*=\s*SealVaultConstants\.{cs_name}', source)
print('C#/production C++ emblem header aliases match')

# Character and damage flags are wire values too, not UI-local classifications.
lengths = (root / "m2dev-server-src/src/common/length.h").read_text(encoding="utf-8")
types = re.search(r"enum ECharType\s*\{([^}]+)\}", lengths)[1]
cpp_types = re.findall(r"\bCHAR_TYPE_\w+", types)
entities = (root / "rokin2-unity/Assets/Scripts/Protocol/EntityPackets.cs").read_text(encoding="utf-8")
cs_types = dict((name, int(value)) for name, value in re.findall(r"(\w+)\s*=\s*(\d+)",
    re.search(r"enum CharacterType\s*:\s*byte\s*\{([^}]+)\}", entities)[1]))
mapping = {"Monster":"MONSTER", "NPC":"NPC", "Stone":"STONE", "Warp":"WARP", "Door":"DOOR",
           "Building":"BUILDING", "Player":"PC", "PolymorphPlayer":"POLYMORPH_PC", "Horse":"HORSE", "Goto":"GOTO"}
assert set(cs_types) == set(mapping)
for cs_name, cpp_name in mapping.items():
    assert cs_types[cs_name] == cpp_types.index("CHAR_TYPE_" + cpp_name), cs_name
battle = (root / "m2dev-server-src/src/game/char_battle.cpp").read_text(encoding="utf-8")
damage = (root / "rokin2-unity/Assets/Scripts/Protocol/CombatPackets.cs").read_text(encoding="utf-8")
cpp_flags = dict((name, int(bit)) for name, bit in re.findall(r"DAMAGE_(\w+)\s*=\s*\(1\s*<<\s*(\d+)\)", battle))
cs_flags = dict((name.upper(), int(bit)) for name, bit in re.findall(r"(\w+)\s*=\s*1\s*<<\s*(\d+)", damage))
for cs_name, cpp_name in {"NORMAL":"NORMAL", "POISON":"POISON", "MISS":"DODGE", "BLOCK":"BLOCK",
                          "PENETRATE":"PENETRATE", "CRITICAL":"CRITICAL"}.items():
    assert cs_flags[cs_name] == cpp_flags[cpp_name], cs_name
print("C#/production C++ entity types and damage flags match")
