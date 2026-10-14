"""The client achievement table must match the server one (targets, points, rewards)."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[3]
server = (root / "m2dev-server-src/src/common/achievements.h").read_text(encoding="utf-8")
client = (root / "m2dev-client/assets/root/uiachievement.py").read_text(encoding="utf-8")
names = {"Dust": 59000, "DraftPower": 205500, "DraftRhythm": 205501, "DraftArea": 205502, "DraftFocus": 205503, "Ink": 205510}
counters = ["Monsters", "Bosses", "Stones", "DungeonStages", "SealFeeds", "MarksStamped", "Refines", "Contracts", "Memories"]
srows = [(counters.index(c), int(t), int(p), names[v], int(n)) for c, t, p, v, n in
         re.findall(r'\{(\w+),(\d+),(\d+),(\w+),(\d+),"\w+"\}', server)]
crows = [tuple(int(x) for x in m) for m in re.findall(r'\((\d+), (\d+), (\d+), (\d+), (\d+), "', client)]
if srows != crows:
    sys.exit(f"client/server achievement tables differ:\n{srows}\n{crows}")
print(f"achievement parity: {len(srows)} rows match")
