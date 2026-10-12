"""Data preservation checks on check_migrations.py's disposable database ONLY."""

TABLES = ('marriage', 'lotto_list', 'monarch', 'monarch_candidacy', 'monarch_election')


def seed(sql):
    sql("INSERT INTO player.marriage VALUES (1,2000000701,2000000702,12345,1700000000);"
        "INSERT INTO player.lotto_list VALUES (2000000701,'ci',2000000701,'2026-01-01');"
        "INSERT INTO player.monarch VALUES (9,2000000701,'2026-01-01',9000000000);"
        "INSERT INTO player.monarch_candidacy VALUES (2000000701,'2026-01-01','ci','2026-01-02');"
        "INSERT INTO player.monarch_election VALUES (2000000701,2000000702,'2026-01-01');"
        "INSERT INTO account.account (id,login,marriage_fast_expire) "
        "VALUES (2000000701,'ci_retirement','2030-01-01');"
        "INSERT INTO player.player (id,account_id,name,gold) "
        "VALUES (2000000701,2000000701,'ci_retirement',987654);"
        "INSERT INTO player.item (id,owner_id,window,pos,count,vnum) "
        "VALUES (2000000701,2000000701,'INVENTORY',0,1,2);")


def snapshot(sql, archived=False):
    prefix = 'retired_007_' if archived else ''
    values = [sql(f"SELECT * FROM player.{prefix}{name} ORDER BY 1;") for name in TABLES]
    values.append(sql(f"SELECT id,login,{prefix}marriage_fast_expire FROM account.account ORDER BY id;"))
    # Owned legacy items must remain loadable; no generic ITEM_NONE purge.
    for name in ('player', 'item', 'item_proto', 'item_award', 'offline_shop_item'):
        columns = sql("SELECT column_name FROM information_schema.columns "
                      f"WHERE table_schema='player' AND table_name='{name}' "
                      "ORDER BY ordinal_position;").splitlines()
        # item_proto contains arbitrary VARBINARY bytes; the text CLI must not
        # attempt to decode them as UTF-8 or silently replace invalid bytes.
        fields = ','.join(f"IF(`{column}` IS NULL,'N',CONCAT('H',HEX(`{column}`)))"
                          for column in columns)
        values.append(sql(f"SELECT {fields} FROM player.{name} ORDER BY 1;"))
    return values


def verify(sql, expected, migration):
    if snapshot(sql, True) != expected:
        raise RuntimeError('007 archive changed persistent records')
    names = ','.join(f"'{name}'" for name in TABLES)
    if sql(f"SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='player' "
           f"AND table_name IN ({names});") != '0':
        raise RuntimeError('007 left active legacy tables')
    # Rollback and reapply in the isolated CI database, including account values.
    renames = ','.join(f'player.retired_007_{name} TO player.{name}' for name in TABLES)
    sql(f'RENAME TABLE {renames}; ALTER TABLE account.account RENAME COLUMN '
        'retired_007_marriage_fast_expire TO marriage_fast_expire;')
    if snapshot(sql) != expected:
        raise RuntimeError('007 rollback changed data')
    sql(migration)
    if snapshot(sql, True) != expected:
        raise RuntimeError('007 reapply changed data')
    print('007 archive, owned data, rollback and reapply passed', flush=True)
