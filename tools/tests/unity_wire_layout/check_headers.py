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
