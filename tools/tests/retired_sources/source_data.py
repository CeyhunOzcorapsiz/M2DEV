"""Validate deployed source data against the compiled server retirement policy."""
from pathlib import Path
import importlib.util,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('prune',ROOT/'tools/retirement/prune_sources.py')
prune=importlib.util.module_from_spec(spec);spec.loader.exec_module(prune)
dump=subprocess.check_output([sys.argv[1],'--dump'],text=True,encoding='utf-8')
retired={int(line.split()[1]) for line in dump.splitlines() if line.startswith('item ')}
assert retired==prune.policy_vnums()
required={38054,38056,38057,50130,50132,52061,71124,71131,71144,71146,71147,71150,71164,30316,30322,74020}
assert required <= retired
names=dict(sorted(prune.aliases().items(),key=lambda pair:-len(pair[0])))
data=ROOT/'m2dev-server/share/locale/english'
table=(data/'special_item_group.txt').read_bytes()
clean,removed=prune.prune(table,retired,names)
assert not removed and clean==table,removed
fixture=b'Group sample\r\n{\r\n Vnum 123\r\n 1\tretired_alias\t1\t10\r\n 2\t10\t1\t20 // keep \xff\r\n}\r\n'
clean,removed=prune.prune(fixture,{71124},{b'retired_alias':71124})
assert removed==[('Group sample',71124)] and b' 1\t10\t1\t20 // keep \xff\r\n' in clean
assert prune.prune(clean,{71124},{b'retired_alias':71124})==(clean,[])
for name in ('mob_drop_item.txt','mob_drop_item_hector.txt','drop_item_group.txt'):
    for number,line in enumerate((data/name).read_bytes().splitlines(),1):
        row=prune.item_row(line,names)
        assert not row or row[1] not in retired,(name,number,row)
sql=(ROOT/'m2dev-server/sql/player.sql').read_text(encoding='latin1')
shop=re.search(r'INSERT INTO \x60shop_item\x60 VALUES (.*?);',sql)
assert shop
for shopid,vnum,count in re.findall(r'\((\d+),(\d+),(\d+)\)',shop[1]):assert int(vnum) not in retired
game=ROOT/'m2dev-server-src/src/game'
manager=(game/'item_manager.cpp').read_text(encoding='utf-8')
drops=manager.split('bool ITEM_MANAGER::CreateDropItem(',1)[1].split('DWORD ITEM_MANAGER::GetRefineFromVnum',1)[0]
assert 'CreateItem(' not in drops,'A normal/quest/configurable event drop bypasses the drop gate'
factory=manager.split('LPITEM ITEM_MANAGER::CreateItem(',1)[1].split('void ITEM_MANAGER::',1)[0]
assert 'RetiredContent::' not in factory,'Do not reject persistent owned item reconstruction'
for file,signature,price in (
    ('shop.cpp','int CShop::Buy(','DWORD dwPrice'),
    ('shopEx.cpp','int CShopEx::Buy(','DWORD dwPrice')):
    method=(game/file).read_text(encoding='utf-8').split(signature,1)[1]
    assert method.index('RetiredContent::ItemVnum')<method.index(price)
quests=data/'quest'
active=(quests/'locale_list').read_text(encoding='utf-8').splitlines()
for name in active:
    if not name.strip() or name.startswith('#'):continue
    content=(quests/name).read_text(encoding='latin1')
    for match in re.finditer(r'pc.give_(?:item2(?:_select)?|bound_starter_item)\s*\(\s*(\d+)',content):
        assert int(match[1]) not in retired,(name,match[0])
assert 'pc.is_retired_item' in (quests/'quest_functions').read_text(encoding='utf-8')
binding=(game/'questlua_pc.cpp').read_text(encoding='utf-8')
assert '{ "is_retired_item", pc_is_retired_item }' in binding
print(f'Compiled policy: {len(retired)} retired vnums; reward tables/aliases, mob sources, SQL NPC shops, active quest literals, load preservation and cost ordering passed')
