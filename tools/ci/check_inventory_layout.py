"""Exercise reversible inventory conversion in the existing disposable migration DB only."""
import subprocess

def check_inventory_layout(sql):
    ids=(2000000801,2000000802,2000000803)
    # Actual schema payload: little endian uint8 type, uint8 old position.
    blob='01A7'+'0295'+'0000'*34
    sql(f"INSERT INTO player.player (id,name,quickslot) VALUES ({ids[0]},'ci_inventory',UNHEX('{blob}')); "
        f"INSERT INTO player.player_deleted (id,name,quickslot) VALUES ({ids[1]},'ci_deleted',UNHEX('{blob}')); "
        f"INSERT INTO player.item (id,owner_id,window,pos,count,vnum) VALUES "
        f"({ids[0]},{ids[0]},'INVENTORY',167,3,27001),"
        f"({ids[1]},{ids[0]},'EQUIPMENT',23,1,18000),"
        f"({ids[2]},{ids[0]},'INVENTORY',44,1,19);")
    snapshot_query=f"SELECT * FROM player.item WHERE id IN ({','.join(map(str,ids))}) ORDER BY id;"
    before=sql(snapshot_query)
    # Baseline characters may have blobs; all of them must survive a round trip.
    blobs_query='SELECT id,HEX(quickslot) FROM player.player ORDER BY id;'
    all_blobs=sql(blobs_query)
    sql('CALL player.m2dev_set_inventory_pages(4);')
    assert sql(f'SELECT pos FROM player.item WHERE id={ids[0]};')=='257'
    assert sql(f'SELECT pos FROM player.item WHERE id={ids[1]};')=='23'
    assert sql(f'SELECT OCTET_LENGTH(quickslot),HEX(LEFT(quickslot,6)) FROM player.player WHERE id={ids[0]};')=='108\t010101029500'
    def fails(statement):
        try:sql(statement)
        except subprocess.CalledProcessError:return
        raise RuntimeError('Unsafe conversion unexpectedly succeeded')
    # Filled page 3 prevents rollback; no partial item/blob/metadata writes.
    sql(f"INSERT INTO player.item (id,owner_id,window,pos,count,vnum) VALUES (2000000804,{ids[0]},'INVENTORY',90,1,19);")
    expanded=sql(snapshot_query);expanded_blobs=sql(blobs_query)
    fails('CALL player.m2dev_set_inventory_pages(2);')
    assert sql('SELECT pages FROM player.inventory_layout;')=='4'
    assert sql(snapshot_query)==expanded and sql(blobs_query)==expanded_blobs
    sql('DELETE FROM player.item WHERE id=2000000804;')
    sql('CALL player.m2dev_set_inventory_pages(2);')
    assert sql(snapshot_query)==before and sql(blobs_query)==all_blobs
    assert sql(f'SELECT HEX(quickslot) FROM player.player_deleted WHERE id={ids[1]};')==blob
    # Corrupt data in the SECOND table must roll back earlier player updates.
    sql(f"UPDATE player.player_deleted SET quickslot=UNHEX('0100') WHERE id={ids[1]};")
    fails('CALL player.m2dev_set_inventory_pages(4);')
    assert sql('SELECT pages FROM player.inventory_layout;')=='2'
    assert sql(snapshot_query)==before and sql(blobs_query)==all_blobs
    sql(f"UPDATE player.player_deleted SET quickslot=UNHEX('{blob}') WHERE id={ids[1]};")
    fails('CALL player.m2dev_set_inventory_pages(3);')
    sql(f'DELETE FROM player.item WHERE id IN ({",".join(map(str,ids))}); '
        f'DELETE FROM player.player WHERE id={ids[0]}; DELETE FROM player.player_deleted WHERE id={ids[1]};')
    print('Inventory conversion, equipment preservation, quickslot roundtrip and rollback passed',flush=True)
