"""Migration 006 probes on check_migrations' disposable instance only."""
import subprocess


def check_transactions(sql):
    def expect(statement, expected):
        actual = sql(statement)
        if actual != expected:
            raise RuntimeError(f"006 transaction schema assertion: expected {expected!r}, got {actual!r}")

    def reject(statement):
        try:
            sql(statement)
        except subprocess.CalledProcessError:
            return
        raise RuntimeError("006 accepted an invalid/duplicate operation or delivery")

    expect("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='player' "
           "AND table_name IN ('player','item','offline_shop','offline_shop_item',"
           "'offline_shop_operation','offline_shop_escrow','offline_shop_delivery') AND engine='InnoDB';", "7")
    expect("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='player' "
           "AND ((table_name='player' AND column_name='economy_revision') OR "
           "(table_name='item' AND column_name='ownership_revision') OR "
           "(table_name='offline_shop' AND column_name='ledger_revision')) "
           "AND column_type='bigint(20) unsigned' AND column_default='0';", "3")
    expect("SELECT gold,economy_revision FROM player.player WHERE id=2000000301;", "123456\t0")
    expect("SELECT source_item_id IS NULL,source_item_revision IS NULL FROM player.offline_shop_item WHERE id=2000000301;", "1\t1")
    operation = ("INSERT INTO player.offline_shop_operation "
                 "(actor_id,operation_id,request_kind,request_hash,status,amount,resulting_gold,resulting_revision,created_at) "
                 "VALUES (2000000301,18446744073709551614,1,UNHEX(REPEAT('AB',32)),1,10,123446,4294967296,4294967296);")
    sql(operation)
    expect("SELECT operation_id,OCTET_LENGTH(request_hash),resulting_revision,created_at FROM "
           "player.offline_shop_operation WHERE actor_id=2000000301;",
           "18446744073709551614\t32\t4294967296\t4294967296")
    reject(operation)  # No second journal result with the same actor/token.
    reject(operation.replace("18446744073709551614", "2").replace("REPEAT('AB',32)", "REPEAT('AB',31)"))
    reject(operation.replace("18446744073709551614", "3").replace(",1,10,123446", ",0,10,123446"))
    reject(operation.replace("18446744073709551614", "4").replace(",1,10,123446", ",1,-1,123446"))
    delivery = ("INSERT INTO player.offline_shop_delivery "
                "(actor_id,operation_id,item_id,item_revision,created_at) "
                "VALUES (2000000301,18446744073709551614,2000000301,4294967296,4294967296);")
    sql(delivery)
    reject(delivery)
    reject(delivery.replace("18446744073709551614", "5"))  # Unknown operation FK.
    sql(operation.replace("18446744073709551614", "6"))
    reject(delivery.replace("18446744073709551614", "6"))  # Same item revision cannot deliver twice.
    sql(delivery.replace("18446744073709551614", "6").replace(",4294967296,4294967296", ",4294967297,4294967296"))
    sql("UPDATE player.offline_shop_item SET source_item_id=2000000301,source_item_revision=4294967296 WHERE id=2000000301;")
    reject("INSERT INTO player.offline_shop_item (id,owner_id,pos,vnum,count,price,source_item_id,source_item_revision) "
           "VALUES (2000000302,2000000301,2,19,1,10,2000000301,4294967296);")
    reject("UPDATE player.offline_shop_item SET source_item_revision=NULL WHERE id=2000000301;")
    # Conditional revision writes: a stale economy snapshot cannot replace a
    # newer balance. Runtime cache/save paths must adopt this guard separately.
    sql("UPDATE player.player SET gold=gold-10,economy_revision=1 WHERE id=2000000301 AND economy_revision=0;")
    expect("UPDATE player.player SET gold=123456 WHERE id=2000000301 AND economy_revision=0; SELECT ROW_COUNT();", "0")
    expect("SELECT gold,economy_revision FROM player.player WHERE id=2000000301;", "123446\t1")
    sql("INSERT INTO player.item (id,owner_id,window,pos,count,vnum,ownership_revision) "
        "VALUES (2000000301,2000000301,'INVENTORY',1,1,19,4294967296);")
    expect("DELETE FROM player.item WHERE id=2000000301 AND owner_id=2000000301 AND ownership_revision=0; SELECT ROW_COUNT();", "0")
    expect("UPDATE player.item SET owner_id=2000000302 WHERE id=2000000301 AND ownership_revision=0; SELECT ROW_COUNT();", "0")
    sql("START TRANSACTION; UPDATE player.player SET gold=gold-10,economy_revision=economy_revision+1 "
        "WHERE id=2000000301 AND economy_revision=1; DELETE FROM player.item WHERE id=2000000301; ROLLBACK;")
    expect("SELECT gold,economy_revision FROM player.player WHERE id=2000000301;", "123446\t1")
    expect("SELECT COUNT(*) FROM player.item WHERE id=2000000301;", "1")
    sql("DELETE FROM player.offline_shop_delivery WHERE actor_id=2000000301; "
        "DELETE FROM player.offline_shop_operation WHERE actor_id=2000000301; "
        "DELETE FROM player.offline_shop_item WHERE id=2000000301; "
        "DELETE FROM player.item WHERE id=2000000301; DELETE FROM player.player WHERE id=2000000301;")
    print("006 journal identity/hash bounds, delivery uniqueness, legacy preservation, revision guards and InnoDB rollback passed", flush=True)
