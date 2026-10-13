"""Dragon Soul -> Seal Dust conversion (013) on the migration runner's empty disposable DB only."""
import subprocess

def check_ds_dust(sql):
    aid,pid,orphan_owner=2000003001,2000003001,2000003099
    def balance():
        return sql(f'SELECT COALESCE(SUM(amount),0) FROM player.material_storage_balance WHERE account_id={aid} AND vnum=59000;')
    sql(f"INSERT INTO player.player(id,account_id,name) VALUES({pid},{aid},'ci_ds');")
    # DS inventory, an equipped deck slot, a stack of 2, a non-DS item and an orphan DS row.
    sql(f"INSERT INTO player.item(id,owner_id,`window`,pos,count,vnum,socket0,attrtype0,attrvalue0) VALUES"
        f"(2000003001,{pid},'DRAGON_SOUL_INVENTORY',0,1,110000,5,1,10),"   # grade0 step0 str0 -> 1
        f"(2000003002,{pid},'EQUIPMENT',122,1,113120,0,0,0),"               # grade3 step1 str2 -> 20*2*6/4=60
        f"(2000003003,{pid},'DRAGON_SOUL_INVENTORY',1,2,117209,0,0,0),"     # grade>4 clamps to 50, step2 -> 150, x2
        f"(2000003004,{pid},'INVENTORY',0,7,30000,0,0,0),"
        f"(2000003005,{orphan_owner},'DRAGON_SOUL_INVENTORY',0,1,110000,0,0,0);")
    sql(f"INSERT INTO player.material_storage_balance(account_id,vnum,amount) VALUES({aid},59000,4);")
    assert sql('CALL player.m2dev_convert_dragon_souls();').splitlines()[-1]=='3'
    assert balance()==str(4+1+60+300),balance()
    assert sql('SELECT COUNT(*) FROM player.item WHERE id BETWEEN 2000003001 AND 2000003003;')=='0'
    # Archived row keeps every column, including sockets and bonuses.
    assert sql("SELECT owner_id,`window`,pos,socket0,attrtype0,attrvalue0 FROM player.retired_ds_item WHERE id=2000003001;")==f"{pid}\tDRAGON_SOUL_INVENTORY\t0\t5\t1\t10"
    assert sql("SELECT item_id,dust FROM player.ds_conversion_log WHERE account_id=2000003001 ORDER BY item_id;")==\
        "2000003001\t1\n2000003002\t60\n2000003003\t300"
    # Non-DS item and unresolvable owner stay untouched.
    assert sql('SELECT COUNT(*) FROM player.item WHERE id IN(2000003004,2000003005);')=='2'
    # Idempotent: a second run (re-migration, restart) never credits again.
    assert sql('CALL player.m2dev_convert_dragon_souls();').splitlines()[-1]=='0'
    assert balance()=='365'
    # A credit that would overflow the uint32 balance aborts everything; nothing is converted or archived.
    sql(f"INSERT INTO player.item(id,owner_id,`window`,pos,count,vnum) VALUES(2000003006,{pid},'DRAGON_SOUL_INVENTORY',2,1,110000);"
        f"UPDATE player.material_storage_balance SET amount=4294967295 WHERE account_id={aid} AND vnum=59000;")
    try:
        sql('CALL player.m2dev_convert_dragon_souls();')
    except subprocess.CalledProcessError:
        pass
    else:
        raise RuntimeError('Overflowing DS credit was accepted')
    assert sql('SELECT COUNT(*) FROM player.item WHERE id=2000003006;')=='1'
    assert sql('SELECT COUNT(*) FROM player.ds_conversion_log WHERE item_id=2000003006;')=='0'
    assert sql('SELECT COUNT(*) FROM player.retired_ds_item WHERE id=2000003006;')=='0'
    assert balance()=='4294967295'
    sql(f'DELETE FROM player.item WHERE id BETWEEN 2000003001 AND 2000003006; DELETE FROM player.retired_ds_item WHERE id BETWEEN 2000003001 AND 2000003006; '
        f'DELETE FROM player.ds_conversion_log WHERE account_id={aid}; DELETE FROM player.material_storage_balance WHERE account_id={aid}; '
        f'DELETE FROM player.player WHERE id={pid};')
    print('DS -> Seal Dust: formula/clamps, account credit, full archive, idempotent rerun, orphan/non-DS untouched and overflow rollback passed',flush=True)
