"""Verify real MSVC preprocessing cannot re-enable disabled optional features."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
FLAGS = ("PERFORMANCE_CROWD", "GRAPHICS_READABILITY", "COMBAT_TRACKER")
out = ROOT / "build/feature-flag-review"
out.mkdir(parents=True, exist_ok=True)
source = out / "flags.cpp"
source.write_text('#include "Locale_inc.h"\n' + "".join(
    "#ifdef ENABLE_%s\nFLAG_%s_ON\n#else\nFLAG_%s_OFF\n#endif\n" % (f, f, f)
    for f in FLAGS), encoding="utf-8")
for enabled in ((), FLAGS, *( (f,) for f in FLAGS )):
    result = subprocess.run(["cl", "/nologo", "/EP", "/TP",
        "/I" + str(ROOT / "m2dev-client-src/src/UserInterface"),
        *["/DENABLE_" + f for f in enabled], str(source)],
        capture_output=True, text=True, check=True)
    markers = [line.strip() for line in result.stdout.splitlines() if line.strip().startswith("FLAG_")]
    assert markers == ["FLAG_" + f + ("_ON" if f in enabled else "_OFF") for f in FLAGS], markers
print("PASS: all off, all on, and independent feature definitions")
