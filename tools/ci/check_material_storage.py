"""Real InnoDB material transfers against check_migrations' disposable schemas only."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import time

def check_material_storage(sql):
    pid,other=2000000901,2000000902
    mat,large=2000000901,2000000902
    def call(token,kind,iid,amount,cell=0,actor=pid,account=pid,vnum=mat):
        return sql(f"CALL player.m2dev_material_transfer({account},{actor},UNHEX('{token:032X}'),{kind},{iid},{vnum},{amount},{cell});")
    def fails(statement):
        try:sql(statement)
        except subprocess.CalledProcessError:return
        raise RuntimeError('Retired ID write unexpectedly succeeded')
    sql('CALL player.m2dev_set_inventory_pages(4);')
    sql(f"INSERT INTO player.player(id,account_id,name) VALUES({pid},{pid},'ci_material'),({other},{other},'ci_foreign'); "
        f"INSERT INTO player.item_proto(vnum,name,locale_name,type,size) VALUES({mat},'ci_material','ci_material',5,1),({large},'ci_armor','ci_armor',2,3); "
        f"INSERT INTO player.material_storage_catalog VALUES({mat}); "
        f"INSERT INTO player.item(id,owner_id,window,pos,count,vnum) VALUES({pid},{pid},'INVENTORY',0,100,{mat});")
    assert call(1,1,pid,100)=='0\t100'
    assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={pid};')=='0'
    assert call(1,1,pid,100)=='0\t100' # Lost COMMIT response replays one committed result.
    assert call(1,1,pid,99)=='2\t0' # Same nonce with a different request is never another operation.
    for statement in (f"INSERT INTO player.item(id,owner_id,count,vnum) VALUES({pid},{pid},100,{mat});",
                      f"REPLACE INTO player.item(id,owner_id,count,vnum) VALUES({pid},{pid},100,{mat});"):
        fails(statement)
    assert sql(f'SELECT amount FROM player.material_storage_balance WHERE account_id={pid} AND vnum={mat};')=='100'
    # Force both CALLs to wait on the same account row before either can debit.
    # With the old procedure, both would open their snapshots before this wait.
    with ThreadPoolExecutor(max_workers=3) as pool:
        gate=pool.submit(sql, f"START TRANSACTION; UPDATE player.material_storage_account SET account_id=account_id WHERE account_id={pid}; "
                         "DO GET_LOCK('ci_material_race_gate',5); DO SLEEP(8); COMMIT; DO RELEASE_LOCK('ci_material_race_gate');")
        deadline=time.monotonic()+3
        while sql("SELECT IS_USED_LOCK('ci_material_race_gate');")=='NULL':
            if time.monotonic()>=deadline:raise RuntimeError('Material race account gate did not acquire its lock')
            time.sleep(0.02)
        racers=[pool.submit(call,*spec) for spec in ((2,2,pid+10,100,10),(3,2,pid+11,100,11))]
        deadline=time.monotonic()+3
        # The instance is disposable and these are its only two waiting transactions.
        while True:
            waiting=sql("SELECT COUNT(*) FROM information_schema.INNODB_TRX WHERE trx_state='LOCK WAIT';")
            if waiting=='2':break
            if time.monotonic()>=deadline:
                raise RuntimeError(f'Both material CALLs must block on the account gate; observed {waiting} waiting transactions')
            # Older InnoDB versions cache this view; allow its refresh interval.
            time.sleep(0.25)
        replies=[race.result() for race in racers]
        gate.result()
    assert sorted(replies)==['0\t0','5\t0'],replies
    assert sql(f'SELECT COUNT(*),SUM(count) FROM player.item WHERE id IN ({pid+10},{pid+11});')=='1\t100'
    winner=(2,pid+10,10) if replies[0].startswith('0') else (3,pid+11,11)
    assert call(winner[0],2,winner[1],100,winner[2])=='0\t0'
    assert call(4,2,pid+12,1,12,actor=other,account=pid)=='3\t0'
    # Named/socketed materials cannot silently lose attributes or DB-only socket3..5.
    for index,column in enumerate(('attrvalue0','socket3')):
        iid=pid+20+index
        sql(f"INSERT INTO player.item(id,owner_id,window,pos,count,vnum,{column}) VALUES({iid},{pid},'INVENTORY',{20+index},5,{mat},1);")
        assert call(10+index,1,iid,5,20+index)=='3\t0'
        assert sql(f'SELECT count,{column} FROM player.item WHERE id={iid};')=='5\t1'
    # A three-cell anchor occupies the destination even without an item row at it.
    sql(f"UPDATE player.material_storage_balance SET amount=20 WHERE account_id={pid} AND vnum={mat}; "
        f"INSERT INTO player.item(id,owner_id,window,pos,count,vnum) VALUES({pid+30},{pid},'INVENTORY',150,1,{large});")
    assert call(20,2,pid+31,5,160)=='4\t20'
    assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={pid+31};')=='0'
    # Failure after debit/INSERT (journal collision) rolls back the entire transfer.
    sql("CREATE TRIGGER player.ci_material_journal_fail BEFORE INSERT ON player.material_storage_operation FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ci injected journal failure';")
    try:
        try:call(21,2,pid+32,5,179)
        except subprocess.CalledProcessError:pass
        else:raise RuntimeError('Injected failure was ignored')
        assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={pid+32};')=='0'
        assert sql(f'SELECT amount FROM player.material_storage_balance WHERE account_id={pid} AND vnum={mat};')=='20'
    finally:sql('DROP TRIGGER player.ci_material_journal_fail;')
    # Technical uint32 balance ceiling, checked before any source item is consumed.
    sql(f"UPDATE player.material_storage_balance SET amount=4294967295 WHERE account_id={pid} AND vnum={mat}; "
        f"INSERT INTO player.item(id,owner_id,window,pos,count,vnum) VALUES({pid+40},{pid},'INVENTORY',40,1,{mat});")
    assert call(30,1,pid+40,1,40)=='4\t4294967295'
    assert sql(f'SELECT count FROM player.item WHERE id={pid+40};')=='1'
    # ID high-water survives deleted item rows, including reserved/failed withdrawal IDs.
    assert int(sql(f'SELECT MAX(item_id) FROM player.material_storage_operation WHERE account_id={pid};'))>=pid+40
    sql(f'DELETE FROM player.material_storage_operation WHERE account_id={pid}; '
        f'DELETE FROM player.material_retired_item WHERE account_id={pid}; '
        f'DELETE FROM player.material_storage_balance WHERE account_id={pid}; '
        f'DELETE FROM player.material_storage_account WHERE account_id={pid}; '
        f'DELETE FROM player.item WHERE owner_id={pid}; '
        f'DELETE FROM player.player WHERE id IN ({pid},{other}); '
        f'DELETE FROM player.item_proto WHERE vnum IN ({mat},{large}); '
        f'DELETE FROM player.material_storage_catalog WHERE vnum={mat};')
    sql('CALL player.m2dev_set_inventory_pages(2);')
    print('Material storage: journal replay, two-connection race, owner/attributes/space/overflow guards and InnoDB rollback passed',flush=True)
