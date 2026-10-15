"""Validate actual bound starter prototypes and quest reward paths."""
import importlib.util
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('starter', ROOT/'tools/starter/generate_bound_starter.py')
starter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(starter)
proto = {int(p[0]): p for line in (ROOT/'m2dev-server/share/conf/item_proto.txt').read_text(encoding='latin1').splitlines()
         if (p := line.split('\t'))[0].isdigit()}
for source, target in starter.MAPPING.items():
    row = proto[target]
    assert set(starter.REQUIRED) <= {f.strip() for f in row[5].split('|')}, target
    assert row[9:13] == ['0']*4, target
    assert row[2:5] == proto[source][2:5], target
    if source < 200000: assert target < 65536, target
for job in range(4):
    for group in (1, 2):
        vnum = 1205000 + job*40 + (group-1)*20
        row = proto[vnum]
        assert row[2:4] == ['ITEM_EMBLEM', 'SEAL_SCHOOL'], vnum
        assert int(row[26]) == job and int(row[27]) == group, (vnum, row[26:28])
        assert (vnum-205000) % 10 == 0
quest = ROOT/'m2dev-server/share/locale/english/quest'
for name in ('give_basic_weapon_new.quest', 'new_player_guide.quest'):
    source = (quest/name).read_text(encoding='utf-8')
    assert 'pc.change_money(' not in source
    assert not re.search(r'pc.give_item2\(\s*59000', source)
    assert 'pc.starter_flow_enabled()' in source
    for match in re.finditer(r'pc.give_bound_starter_item\(\s*(\d+)', source):
        assert int(match[1]) in starter.MAPPING.values(), match[0]
assert 'new_player_guide.quest' in (quest/'locale_list').read_text(encoding='utf-8')
assert starter.MAPPING[22000] == 60083 and starter.MAPPING[50052] == 60089
print(f'Starter: {len(starter.MAPPING)} bound prototypes, 8 subclass cores and quest reward paths verified')
