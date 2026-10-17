"""Prepare an isolated loopback MariaDB. Source access is read-only, never DROP.

Copies schemas/routines and an explicit non-player static-data allowlist only.
Existing target directories are never overwritten or deleted.
"""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import time

from live_fixture import ROOT, MYSQL, FixtureDatabase


STATIC = {
    'player': ('item_proto', 'mob_proto', 'item_attr', 'item_attr_rare', 'skill_proto',
               'refine_proto', 'shop', 'shop_item', 'object_proto', 'building_proto', 'inventory_layout'),
    'common': ('locale',),
}


def prepare(source_port, port, directory, binaries):
    directory = directory.resolve()
    if not directory.is_relative_to((ROOT / 'build').resolve()) or directory == (ROOT / 'build').resolve():
        raise RuntimeError('Test instance must live inside a dedicated build subdirectory')
    if port == source_port or not 1 <= port <= 65535:
        raise RuntimeError('Source and test ports must differ')
    manifest = directory / 'instance.json'
    if manifest.exists():
        FixtureDatabase(port=port, client=binaries / 'mariadb.exe', manifest=manifest).verify_isolated()
        print('Existing isolated instance verified; no schema/data overwritten')
        return
    if directory.exists():
        raise RuntimeError('Target already exists; inspect it before choosing a new empty directory')
    with socket.socket() as check:
        if check.connect_ex(('127.0.0.1', port)) == 0:
            raise RuntimeError('Test port already occupied; no instance was changed')
    directory.mkdir(parents=True)
    data = directory / 'data'
    with (directory / 'install.log').open('wb') as log:
        result = subprocess.run([str(binaries / 'mariadb-install-db.exe'), f'--datadir={data}',
                                 f'--port={port}', '--silent'], stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError('Isolated MariaDB initialization failed; inspect local install.log')
    with (directory / 'server.log').open('ab') as log:
        process = subprocess.Popen([str(binaries / 'mariadbd.exe'), '--no-defaults', f'--datadir={data}',
            f'--port={port}', '--bind-address=127.0.0.1', '--innodb-buffer-pool-size=128M', '--console'],
            stdout=log, stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    settings = dict(kind='rokin2-isolated-u04', port=port, datadir=str(data), pid=process.pid,
                    account_database='account', player_database='player')
    # Pending metadata is not accepted by the fixture launcher on a partial import.
    (directory / 'instance.pending.json').write_text(json.dumps(settings, indent=2), encoding='utf-8')
    target_environment = os.environ.copy()
    target_environment.pop('MYSQL_PWD', None)
    client = [str(binaries / 'mariadb.exe'), '--no-defaults', '--protocol=TCP', '--host=127.0.0.1',
              f'--port={port}', '--user=root', '-N', '-B']
    deadline = time.monotonic() + 30
    while True:
        result = subprocess.run(client, input='SELECT @@port,@@datadir;', text=True,
            capture_output=True, env=target_environment)
        if result.returncode == 0:
            actual_port, actual_data = result.stdout.strip().split('\t')
            if int(actual_port) != port or Path(actual_data).resolve() != data:
                raise RuntimeError('Target identity mismatch; no schema was imported')
            break
        if process.poll() is not None or time.monotonic() > deadline:
            raise RuntimeError('Isolated MariaDB startup failed; inspect local server.log')
        time.sleep(.25)
    source = FixtureDatabase(port=source_port, client=binaries / 'mariadb.exe')
    dump = [str(binaries / 'mariadb-dump.exe'), '--no-defaults', '--protocol=TCP',
            '--host=127.0.0.1', f'--port={source_port}', '--user=root', '--skip-lock-tables']

    def copy_sql(name, dump_arguments, database=None):
        path = directory / name
        with path.open('wb') as output, (directory / 'dump.stderr.log').open('ab') as errors:
            result = subprocess.run(dump + dump_arguments, stdout=output, stderr=errors)
        if result.returncode:
            raise RuntimeError('Read-only source dump failed; inspect local dump.stderr.log')
        with path.open('rb') as sql, (directory / 'import.stderr.log').open('ab') as errors:
            result = subprocess.run(client + ([database] if database else []), stdin=sql,
                stdout=subprocess.DEVNULL, stderr=errors, env=target_environment)
        if result.returncode:
            raise RuntimeError('Isolated import failed; inspect local import.stderr.log')

    copy_sql('schema.sql', ['--no-data', '--routines', '--skip-events', '--skip-triggers',
        '--databases', 'account', 'player', 'common', 'log'])
    for database, candidates in STATIC.items():
        existing = set(source.sql(f"SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA='{database}';").splitlines())
        tables = [name for name in candidates if name in existing]
        if tables:
            copy_sql(database + '-static.sql', ['--no-create-info', '--skip-triggers', database] + tables, database)
    manifest.write_text(json.dumps(settings, indent=2), encoding='utf-8')
    FixtureDatabase(port=port, client=binaries / 'mariadb.exe', manifest=manifest).verify_isolated()
    print(f'Isolated test database ready: loopback:{port}; {manifest}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-port', type=int, default=3306)
    parser.add_argument('--port', type=int, default=3307)
    parser.add_argument('--directory', type=Path, default=ROOT / 'build/unity-test-db')
    parser.add_argument('--binaries', type=Path, default=MYSQL.parent)
    args = parser.parse_args()
    prepare(args.source_port, args.port, args.directory, args.binaries)
