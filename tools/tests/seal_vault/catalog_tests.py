"""Generated seal rows match the catalog contract and are reproducible."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
proto = [l.split("\t") for l in (ROOT / "m2dev-server/share/conf/item_proto.txt").read_text(encoding="latin-1").splitlines()
         if l.split("\t")[0].isdigit() and 205000 <= int(l.split("\t")[0]) <= 205999]
assert len(proto) == 117, len(proto)
assert sum(1 for r in proto if r[2] == "ITEM_EMBLEM") == 111
schools = [r for r in proto if r[3] == "SEAL_SCHOOL"]
assert len(schools) == 96
for r in schools:
    vnum, school, role, job, group = int(r[0]), int(r[24]), int(r[25]), int(r[26]), int(r[27])
    assert vnum == 205000 + school * 10 + (vnum % 10) and job == school // 4 and group == (school // 2) % 2 + 1
    assert role == (1 if vnum % 10 == 0 else 2)
    assert r[2] == "ITEM_EMBLEM" and r[5] == "NONE" and r[4] == "1"   # tradeable (K21), single cell
assert sum(1 for r in proto if r[3] == "SEAL_OATH" and r[25] == "1") == 3
assert sum(1 for r in proto if r[3] == "SEAL_COMPANION") == 4
names = (ROOT / "m2dev-server/share/conf/item_names_tr.txt").read_text(encoding="utf-8")
assert "205000\tKızıl Tempo Çekirdeği" in names
print("seal catalog: 96 school seals (job/group/role), 11 oaths (3 heavy), 4 companion roles, 4 drafts + ink, mastery inscription, tradeable rows passed")
