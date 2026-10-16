"""Copy a local runtime into build/ and bind its SQL only to the isolated DB.

Never edits the installed server. Private test-only DB credentials stay in build/.
"""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import time

from live_fixture import ROOT, FixtureDatabase


def replace(text, key, value, separator=':'):
    result, count = re.subn(r'(?im)^' + re.escape(key) + r'\s*[:=].*$',
                           key + (' = ' if separator == '=' else ': ') + value, text)
    if count != 1:
        raise RuntimeError('Missing or duplicate runtime configuration key: ' + key)
    return result


def isolated_addresses(config):
    # Independent directives: BIND_IP must never overwrite the advertised IP.
    config = re.sub(r'(?im)^\s*(?:BIND_IP|PUBLIC_IP)\s*:.*\n?', '', config)
    return config + '\nBIND_IP: 127.0.0.1\nPUBLIC_IP: 127.0.0.1\n'


def overlay_tracked_assets(cwd):
    # Installed assets can predate reviewed prototypes/retirement data. Overlay
    # current tracked content into the COPY; preserve generated private SQL config.
    files = subprocess.check_output(['git', 'ls-files', '-z', '--',
        'm2dev-server/share/conf', 'm2dev-server/share/locale', 'm2dev-server/share/data'], cwd=ROOT)
    base = ROOT / 'm2dev-server/share'
    for raw in files.split(b'\0'):
        if not raw:
            continue
        origin = ROOT / os.fsdecode(raw)
        relative = origin.relative_to(base)
        if relative.as_posix() in ('conf/game.txt', 'conf/db.txt', 'conf/CMD') or not origin.is_file():
            continue
        target = cwd / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origin, target)


def acceptance_assets(cwd):
    """Controlled NPC HP/drop only in the disposable COPY, never source balance."""
    cwd = cwd.resolve()
    if not cwd.is_relative_to((ROOT / 'build').resolve()):
        raise RuntimeError('Acceptance assets must stay inside build/')
    proto = cwd / 'conf/mob_proto.txt'
    rows = [line.split('\t') for line in proto.read_text(encoding='utf-8').splitlines()]
    hp = rows[0].index('MAX_HP')
    found = 0
    for row in rows[1:]:
        if row[0] in ('101', '171'):
            row[hp] = '1200'
            found += 1
    if found != 2:
        raise RuntimeError('Controlled acceptance mobs missing')
    proto.write_text('\n'.join('\t'.join(row) for row in rows) + '\n', encoding='utf-8')
    drops = cwd / 'locale/english/mob_drop_item.txt'
    text = drops.read_text(encoding='utf-8')
    if 'U04Fixture' in text:
        raise RuntimeError('Acceptance drop groups already present')
    for mob in (101, 171):
        text += f'\nGroup U04Fixture{mob}\n{{\n Mob {mob}\n Type limit\n level_limit 1\n 1 27001 1 1\n}}\n'
    drops.write_text(text, encoding='utf-8')


def check_ports():
    for port in (19000, 21000, 21011, 22000, 22011):
        with socket.socket() as probe:
            # Exclusive bind: refuse before generating config or altering SQL.
            if os.name == 'nt':
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            probe.bind(('127.0.0.1', port))


def prepare(source, destination, start=False):
    destination = destination.resolve()
    if not destination.is_relative_to((ROOT / 'build').resolve()) or destination == (ROOT / 'build').resolve():
        raise RuntimeError('Runtime must be in its own build subdirectory')
    db = FixtureDatabase()
    db.verify_isolated()
    if destination.exists():
        raise RuntimeError('Runtime already exists; no files or processes changed')
    if not (source / 'share/conf/game.txt').is_file():
        raise RuntimeError('Expected a local installed server with share/conf/game.txt')
    check_ports()
    password = secrets.token_hex(16)
    user = 'u04_' + secrets.token_hex(6)
    db.sql(f"CREATE DATABASE IF NOT EXISTS hotbackup; " + ' '.join(
        f"CREATE USER '{user}'@'{host}' IDENTIFIED BY '{password}'; " + ' '.join(
            f"GRANT ALL ON {schema}.* TO '{user}'@'{host}';"
            for schema in ('account', 'player', 'common', 'log', 'hotbackup'))
        for host in ('localhost', '127.0.0.1')))
    destination.mkdir(parents=True)
    private = destination / 'connection.json'
    private.write_text(json.dumps(dict(user=user, password=password, port=db.port)), encoding='utf-8')
    os.chmod(private, 0o600)
    game_config = (source / 'share/conf/game.txt').read_text(encoding='utf-8')
    for key, schema in (('ACCOUNT_SQL', 'account'), ('PLAYER_SQL', 'player'),
                        ('COMMON_SQL', 'common'), ('LOG_SQL', 'log')):
        game_config = replace(game_config, key, f'127.0.0.1 {user} {password} {schema} {db.port}')
    game_config = replace(game_config, 'DB_PORT', '19000')
    game_config = replace(game_config, 'ADMINPAGE_PASSWORD', secrets.token_hex(16))
    # Binding is not advertising. Avoid inheriting an old BIND_IP/PUBLIC_IP
    # entry from the installed setup; the disposable runtime declares both.
    game_config = isolated_addresses(game_config)
    db_config = (source / 'share/conf/db.txt').read_text(encoding='utf-8')
    for key, schema in (('SQL_ACCOUNT', 'account'), ('SQL_PLAYER', 'player'),
                        ('SQL_COMMON', 'common'), ('SQL_HOTBACKUP', 'hotbackup')):
        db_config = replace(db_config, key, f'"127.0.0.1 {schema} {user} {password} {db.port}"', '=')
    db_config = replace(db_config, 'BIND_PORT', '19000', '=')
    cores = []
    for name, folder, binary, port, p2p in (
        ('db', 'channels/db', 'db.exe', 19000, 0),
        ('auth', 'channels/auth', 'game.exe', 21000, 22000),
        ('game', 'channels/channel1/core1', 'game.exe', 21011, 22011)):
        cwd = destination / name
        cwd.mkdir()
        for asset in ('data', 'locale', 'mark'):
            origin = source / 'share' / asset
            if origin.exists():
                shutil.copytree(origin, cwd / asset)
        shutil.copytree(source / 'share/conf', cwd / 'conf')
        overlay_tracked_assets(cwd)
        acceptance_assets(cwd)
        (cwd / 'conf/game.txt').write_text(game_config, encoding='utf-8')
        (cwd / 'conf/db.txt').write_text(db_config, encoding='utf-8')
        if name != 'db':
            config = (source / folder / 'CONFIG').read_text(encoding='utf-8')
            config = replace(config, 'PORT', str(port))
            config = replace(config, 'P2P_PORT', str(p2p))
            config = isolated_addresses(config)
            if name == 'game':
                config = replace(config, 'MAP_ALLOW', '41')
            (cwd / 'CONFIG').write_text(config, encoding='utf-8')
        image = cwd / (name + '.exe')
        shutil.copy2(ROOT / 'build/server-live/bin' / binary, image)
        cores.append(dict(name=name, exe=str(image), cwd=str(cwd), port=port))
    (destination / 'runtime.json').write_text(json.dumps(cores, indent=2), encoding='utf-8')
    if start:
        for core in cores:
            with (Path(core['cwd']) / 'stdout.log').open('wb') as output, (Path(core['cwd']) / 'stderr.log').open('wb') as errors:
                process = subprocess.Popen([core['exe']], cwd=core['cwd'], stdout=output, stderr=errors,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
            core['pid'] = process.pid
            (destination / 'runtime.json').write_text(json.dumps(cores, indent=2), encoding='utf-8')
            time.sleep(3 if core['name'] == 'db' else 1)
    print('Isolated runtime prepared; configs and process record: ' + str(destination))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('C:/Users/Ceyhun/Desktop/M2DEV/m2dev-server'))
    parser.add_argument('--destination', type=Path, default=ROOT / 'build/unity-test-runtime')
    parser.add_argument('--start', action='store_true')
    args = parser.parse_args()
    prepare(args.source, args.destination, args.start)
