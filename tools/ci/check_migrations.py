"""Validate migration copies and apply them to an EMPTY, disposable MariaDB instance.

This imports repository baseline dumps, which DROP tables. Never target a live DB.
MYSQL_PWD is read by the MariaDB client; credentials are never passed on the command line.
"""

import argparse
import ipaddress
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MIGRATIONS = ROOT / "sql" / "migrations"
DEPLOY = ROOT / "m2dev-server" / "sql"
DATABASES = ("account", "common", "log", "player", "hotbackup")


def migration_files():
    files = sorted(MIGRATIONS.glob("*.sql"))
    if not files:
        raise RuntimeError("No migrations found")
    seen = set()
    for path in files:
        match = re.fullmatch(r"(\d{3})_[a-z0-9_]+\.sql", path.name)
        if not match:
            raise RuntimeError(f"Invalid migration filename: {path.name}")
        number = int(match[1])
        if number in seen:
            raise RuntimeError(f"Duplicate migration number: {number:03d}")
        seen.add(number)
        copy = DEPLOY / path.name
        if not copy.is_file() or path.read_bytes() != copy.read_bytes():
            raise RuntimeError(f"Missing or different deployment copy: {path.name}")
    if sorted(seen) != list(range(1, max(seen) + 1)):
        raise RuntimeError("Migration numbering must be contiguous from 001")
    # tools/dev/m2dev.py finds pending migrations on a developer DB through one probe per migration.
    sys.path.insert(0, str(ROOT / "tools" / "dev"))
    from m2dev import PROBES
    if set(PROBES) != seen:
        raise RuntimeError(f"tools/dev/m2dev.py PROBES must list exactly the migrations: {sorted(seen ^ set(PROBES))}")
    extra = {p.name for p in DEPLOY.glob("[0-9][0-9][0-9]_*.sql")} - {p.name for p in files}
    if extra:
        raise RuntimeError(f"Deployment migrations without canonical source: {sorted(extra)}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Only validate names and copies")
    parser.add_argument("--client", default="mariadb")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--user", default="root")
    args = parser.parse_args()
    files = migration_files()
    print(f"Validated {len(files)} numbered migration deployment copies", flush=True)
    if args.check_only:
        return
    try:
        loopback = ipaddress.ip_address(args.host).is_loopback
    except ValueError:
        loopback = args.host.lower() == "localhost"
    if not loopback:
        parser.error("Baseline import requires a loopback host and an empty disposable instance")
    command = [args.client, "--no-defaults", "--protocol=TCP", f"--host={args.host}",
               f"--port={args.port}", f"--user={args.user}", "--batch", "--skip-column-names",
               "--binary-mode", "--default-character-set=utf8mb4"]

    def sql(statement):
        data = statement.encode("utf-8") if isinstance(statement, str) else statement
        return subprocess.run(command, input=data, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, check=True).stdout.decode("utf-8").strip()

    # Refuse baseline imports if any target schema already contains tables.
    names = ",".join(f"'{name}'" for name in DATABASES)
    existing = sql(f"SELECT COUNT(*) FROM information_schema.tables WHERE table_schema IN ({names});")
    if existing != "0":
        raise RuntimeError("Refusing to import: target schemas contain tables; use an isolated empty instance")
    version=sql("SELECT VERSION();")
    snapshot=sql("SHOW VARIABLES LIKE 'innodb_snapshot_isolation';")
    print(f"MariaDB {version}; {snapshot}",flush=True)
    if version.startswith('11.8.') and snapshot!='innodb_snapshot_isolation\tON':
        raise RuntimeError('MariaDB 11.8 regression must run with snapshot isolation ON')
    for name in DATABASES:
        sql(f"CREATE DATABASE IF NOT EXISTS `{name}`;")
        baseline = DEPLOY / ("hotbackup_(empty).sql" if name == "hotbackup" else f"{name}.sql")
        sql(f"USE `{name}`;\n".encode() + baseline.read_bytes())
        print(f"Imported baseline {name}", flush=True)

    for path in files:
        if path.name == "007_retire_legacy_systems.sql":
            from check_legacy_retirement import seed, snapshot, verify
            seed(sql)
            retirement_before = snapshot(sql)
        if path.name == "006_offline_shop_transactions.sql":
            sql("INSERT INTO player.player (id,name,gold) VALUES (2000000301,'ci_v2_preserve',123456); "
                "INSERT INTO player.offline_shop_item (id,owner_id,pos,vnum,count,price) "
                "VALUES (2000000301,2000000301,1,19,1,10);")
        if path.name == "005_starmap_sanitize.sql":
            sql("INSERT INTO player.player (id, name, mastery_level, starmap) VALUES "
                "(2000000001, 'ci_legacy_blob', 0, UNHEX(REPEAT('FF', 160))), "
                "(2000000002, 'ci_valid_blob', 1, UNHEX(REPEAT('01', 160)));")
        print(f"Applying {path.name}", flush=True)
        sql(path.read_bytes())
        if path.name == "007_retire_legacy_systems.sql":
            verify(sql, retirement_before, path.read_bytes())
        if path.name == "005_starmap_sanitize.sql":
            result = sql("SELECT id, OCTET_LENGTH(starmap), HEX(LEFT(starmap, 1)) "
                         "FROM player.player WHERE id IN (2000000001, 2000000002) ORDER BY id;")
            if result != "2000000001\t0\t\n2000000002\t160\t01":
                raise RuntimeError(f"005 cleanup regression: {result!r}")
            sql("DELETE FROM player.player WHERE id IN (2000000001, 2000000002);")

    from check_inventory_layout import check_inventory_layout
    check_inventory_layout(sql)
    from check_material_storage import check_material_storage
    check_material_storage(sql)
    from check_account_storage import check_account_storage
    check_account_storage(sql)
    from check_mailbox import check_mailbox
    check_mailbox(sql)
    from check_ds_dust import check_ds_dust
    check_ds_dust(sql)
    from check_skill_marks import check_skill_marks
    check_skill_marks(sql)
    from check_market_history import check_market_history
    check_market_history(sql)
    from check_attr_refine import check_attr_refine
    check_attr_refine(sql)
    from check_memories import check_memories
    check_memories(sql)
    from check_starter_reward import check_starter_reward
    check_starter_reward(sql)

    # Verify the historical schema guarantees after the complete migration chain.
    checks = [
        ("SELECT COUNT(*) FROM information_schema.columns WHERE "
         "(table_schema='player' AND table_name IN ('player','player_deleted') "
         "OR table_schema='log' AND table_name='levellog') AND column_name='level' "
         "AND data_type='smallint' AND column_type LIKE '%unsigned%';", "3"),
        ("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='player' "
         "AND table_name IN ('player','player_deleted') AND column_name='starmap' "
         "AND data_type='varbinary' AND character_maximum_length=160;", "2"),
        ("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='player' "
         "AND table_name='offline_shop_item' AND column_name REGEXP '^attr_(type|value)[0-6]$';", "14"),
        ("SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema='player' "
         "AND table_name='offline_shop_item' AND index_name='idx_offline_shop_item_vnum';", "1"),
    ]
    for query, expected in checks:
        actual = sql(query)
        if actual != expected:
            raise RuntimeError(f"Migration schema assertion failed: expected {expected}, got {actual}")
    from check_offline_shop_search import check_search
    check_search(sql)
    from check_offline_shop_info import check_info
    check_info(sql)
    from check_offline_shop_transactions import check_transactions
    check_transactions(sql)
    from m2dev import PROBES
    for number, probe in sorted(PROBES.items()):
        if int(sql(probe + ";") or 0) == 0:
            raise RuntimeError(f"m2dev.py probe for migration {number:03d} finds nothing after the full chain")
    print("All migrations and historical schema/data assertions passed", flush=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"MariaDB failed: {error.stderr.decode('utf-8', errors='replace')}") from error
    except (RuntimeError, OSError) as error:
        raise SystemExit(str(error)) from error
