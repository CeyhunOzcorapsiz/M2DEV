"""Account vault transactions on the migration runner's empty disposable DB only."""
from concurrent.futures import ThreadPoolExecutor
import subprocess

def check_account_storage(sql):
    aid,pid,other,foreign=2000001001,2000001001,2000001002,2000001003
    iid,vnum=2000001001,2000001001
    def call(nonce,kind,identity=iid,actor=pid,cell=0,account=aid,proto=vnum,count=1,size=3):
        return sql(f"CALL player.m2dev_account_transfer({account},{actor},UNHEX('{nonce:032X}'),{kind},{identity},{proto},{count},{size},{cell});")
    def status(result):return result.split('\t')[0]
    def fails(statement):
        try:sql(statement)
        except subprocess.CalledProcessError:return
        raise RuntimeError('Expected guarded SQL rejection')
    sql('CALL player.m2dev_set_inventory_pages(4);')
    sql(f"INSERT INTO player.player(id,account_id,name) VALUES({pid},{aid},'ci_account'),({other},{aid},'ci_alt'),({foreign},{foreign},'ci_foreign'); "
        f"INSERT INTO player.item_proto(vnum,name,locale_name,type,size) VALUES({vnum},'ci_account_armor','ci_account_armor',2,3); "
        f"INSERT INTO player.account_storage_catalog VALUES({vnum},3); "
        f"INSERT INTO player.item(id,owner_id,window,pos,count,vnum,socket0,socket3,attrtype0,attrvalue0) VALUES({iid},{pid},'INVENTORY',0,1,{vnum},4294967295,12345,7,-123);")
    first=call(1,1);assert status(first)=='0'
    assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={iid};')=='0'
    assert sql(f'SELECT id,socket0,socket3,attrtype0,attrvalue0,ownership_revision FROM player.account_storage_item WHERE id={iid};')==f'{iid}\t4294967295\t12345\t7\t-123\t1'
    assert call(1,1)==first and status(call(1,1,count=2))=='2'
    for verb in ('INSERT','REPLACE'):
        fails(f'{verb} INTO player.item(id,owner_id,vnum,count) VALUES({iid},{pid},{vnum},1);')
    assert status(call(2,2,actor=foreign,account=foreign))=='3'
    # Same account, two real characters/connections: one delivery, one denial.
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda spec:call(*spec),((3,2,iid,pid,30),(4,2,iid,other,31))))
    assert sorted(map(status,results))==['0','3'],results
    winner,cell,token=(pid,30,3) if status(results[0])=='0' else (other,31,4)
    expected=f'{iid}\t{winner}\t{cell}\t1\t4294967295\t12345\t7\t-123\t2'
    assert sql(f'SELECT id,owner_id,pos,count,socket0,socket3,attrtype0,attrvalue0,ownership_revision FROM player.item WHERE id={iid};')==expected
    receipt=call(token,2,actor=winner,cell=cell)
    assert receipt==results[0 if token==3 else 1]
    # Immutable receipt survives later property changes; duplicate doesn't overwrite them.
    sql(f'UPDATE player.item SET attrvalue0=-42 WHERE id={iid};')
    assert call(token,2,actor=winner,cell=cell)==receipt
    assert sql(f'SELECT attrvalue0 FROM player.item WHERE id={iid};')=='-42'
    assert status(call(5,1,actor=winner,cell=cell))=='0'
    # Destination overlap: any one of a 3-cell target's cells being occupied is enough.
    sql(f"INSERT INTO player.item(id,owner_id,window,pos,count,vnum) VALUES({iid+10},{pid},'INVENTORY',10,1,{vnum});")
    assert status(call(6,2,cell=0))=='4'
    assert sql(f'SELECT COUNT(*) FROM player.account_storage_item WHERE id={iid};')=='1'
    fails(f"CALL player.m2dev_account_transfer({aid},{pid},UNHEX('{7:032X}'),2,{iid},{vnum},1,3,44);")
    # An exception after source removal must restore both ownership and properties.
    sql("CREATE TRIGGER player.ci_account_delivery_fail AFTER INSERT ON player.item FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ci account injected failure';")
    try:
        try:call(8,2,cell=30)
        except subprocess.CalledProcessError:pass
        else:raise RuntimeError('Injected delivery failure ignored')
        assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={iid};')=='0'
        assert sql(f'SELECT attrvalue0,socket3 FROM player.account_storage_item WHERE id={iid};')=='-42\t12345'
    finally:sql('DROP TRIGGER player.ci_account_delivery_fail;')
    # Fill all vault anchors, then a deposit keeps its original live item on Full.
    sql(f'DELETE FROM player.account_storage_item WHERE id={iid};')
    for slot in range(180):
        sql(f"INSERT INTO player.account_storage_item(id,owner_id,pos,count,vnum,account_id,slot,size) VALUES({iid+100+slot},{pid},0,1,{vnum},{aid},{slot},1);")
    sql(f"INSERT INTO player.item(id,owner_id,window,pos,count,vnum) VALUES({iid+500},{pid},'INVENTORY',30,1,{vnum});")
    assert status(call(9,1,identity=iid+500,cell=30))=='4'
    assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={iid+500};')=='1'
    assert int(sql(f'SELECT MAX(id) FROM player.account_storage_operation WHERE account_id={aid};'))>=iid+500
    # Boot allocation must stay above BOTH held and historical IDs after live rows disappear.
    bounds=f'BETWEEN {iid} AND {iid+1000}'
    high_water=(f'SELECT MAX(id) FROM (SELECT MAX(id) AS id FROM '
                f'(SELECT MAX(id) AS id FROM player.item WHERE id {bounds} UNION ALL '
                f'SELECT MAX(item_id) FROM player.material_retired_item WHERE item_id {bounds} UNION ALL '
                f'SELECT MAX(item_id) FROM player.material_storage_operation WHERE item_id {bounds}) material_ids UNION ALL '
                f'SELECT MAX(id) FROM player.account_storage_item WHERE id {bounds} UNION ALL '
                f'SELECT MAX(id) FROM player.account_storage_operation WHERE id {bounds}) all_ids;')
    assert int(sql(high_water))==iid+500
    sql(f'DELETE FROM player.account_storage_item WHERE account_id={aid}; DELETE FROM player.account_storage_operation WHERE account_id IN({aid},{foreign}); '
        f'DELETE FROM player.item WHERE owner_id IN({pid},{other}); DELETE FROM player.player WHERE id IN({pid},{other},{foreign}); '
        f'DELETE FROM player.account_storage_catalog WHERE vnum={vnum}; DELETE FROM player.item_proto WHERE vnum={vnum}; '
        f'DELETE FROM player.material_storage_account WHERE account_id IN({aid},{foreign});')
    sql('CALL player.m2dev_set_inventory_pages(2);')
    print('Account vault: original ID/all sockets/attributes, immutable replay, two-character race, guarded stale INSERT/REPLACE, multi-cell/full/owner and InnoDB rollback passed',flush=True)
