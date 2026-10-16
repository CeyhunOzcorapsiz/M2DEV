"""Create/block fixtures only in a verified, separate local test instance.

Plaintext credentials live only in this process/child environment. This script
does not run migrations, reset schemas, grant GM rights or touch existing items.
"""
import hashlib
import argparse
import ctypes
import json
import os
from pathlib import Path
import secrets
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
MYSQL = Path('C:/Program Files/MariaDB 13.0/bin/mariadb.exe')


class FixtureDatabase:
    def __init__(self, port=3307, account='account', player='player', user='root',
                 client=MYSQL, manifest=None):
        if not 1 <= port <= 65535:
            raise ValueError('Invalid database port')
        for name in (account, player):
            if not re.fullmatch(r'[a-z][a-z0-9_]{0,63}', name) or name in (
                    'mysql', 'sys', 'information_schema', 'performance_schema'):
                raise ValueError('Invalid fixture database identifier')
        self.port, self.account, self.player = port, account, player
        self.user, self.client = user, Path(client)
        self.manifest = Path(manifest or ROOT / 'build/unity-test-db/instance.json')

    def sql(self, statement):
        process = subprocess.run([str(self.client), '--no-defaults', '--protocol=TCP',
            '--host=127.0.0.1', f'--port={self.port}', f'--user={self.user}', '--connect-timeout=5',
            '-N', '-B'], input=statement, capture_output=True, text=True)
        if process.returncode:
            # Diagnostics can contain statements/hashes. Never print them.
            raise RuntimeError(f'Local fixture SQL failed (exit {process.returncode})')
        return process.stdout.strip()

    def verify_isolated(self):
        try:
            settings = json.loads(self.manifest.read_text(encoding='utf-8'))
            data = Path(settings['datadir']).resolve()
            if (settings['kind'] != 'rokin2-isolated-u04' or settings['port'] != self.port
                    or settings['account_database'] != self.account
                    or settings['player_database'] != self.player
                    or not data.is_relative_to((ROOT / 'build').resolve())):
                raise ValueError()
        except (OSError, ValueError, KeyError, TypeError):
            raise RuntimeError('Prepare a separate test database first; fixture writes are disabled') from None
        actual_port, actual_data = self.sql('SELECT @@port, @@datadir;').split('\t')
        if int(actual_port) != self.port or Path(actual_data).resolve() != data:
            raise RuntimeError('Database instance identity mismatch; fixture writes are disabled')


def run_child(command, environment):
    if environment.get('ROKIN_LIVE_SYSTEMS') == '1' and '--rokin-live' not in command:
        raise RuntimeError('System acceptance requires the explicit Unity live runner')
    result = subprocess.run(command, cwd=ROOT, env=environment, timeout=300)
    if result.returncode or '--rokin-live' not in command:
        return result.returncode
    # Windows Unity can exit 0 even after Application.Quit(1). Require fresh,
    # matching evidence instead of treating the process exit as acceptance.
    path = Path(environment['ROKIN_LIVE_EVIDENCE_DIR']) / 'live-result.json'
    print(f'Live acceptance evidence: {path}', flush=True)
    try:
        evidence = json.loads(path.read_text(encoding='utf-8'))
        passed = (evidence.get('runId') == environment['ROKIN_LIVE_RUN_ID']
            and evidence.get('success') is True
            and evidence.get('liveServer') is True
            and evidence.get('unityPlayer') is True
            and evidence.get('moveObservedByOtherClient') is True
            and evidence.get('stopObservedByOtherClient') is True
            and isinstance(evidence.get('damage'), int) and evidence['damage'] > 0)
        if environment.get('ROKIN_LIVE_SYSTEMS') == '1':
            passed = passed and all(evidence.get(key) is True for key in (
                'fullSystems', 'sealEquipped', 'sealUnequipped', 'sealReequipped',
                'tempoTriggered', 'wrongOwnerRejected', 'lootRemovedBoth', 'sessionCleared'))
            passed = passed and evidence.get('relogCount') == 2 and evidence.get('tempoDamage', 0) > 0 and evidence.get('lootCount', 0) > 0
            passed = passed and all(type(evidence.get(key)) is int and 0 <= evidence[key] <= 200
                for key in ('ownerLootDistance', 'otherLootDistance'))
    except (OSError, ValueError, TypeError):
        passed = False
    if not passed:
        print('Live acceptance FAILED; process exit 0 is not a pass.', flush=True)
        return 1
    return 0


def create_fixture(db, offset=0):
    x = int(os.environ.get('ROKIN_LIVE_SPAWN_X', '957650')) + offset
    y = int(os.environ.get('ROKIN_LIVE_SPAWN_Y', '247350'))
    if not (952650 <= x <= 962650 and 242350 <= y <= 252350):
        raise RuntimeError('Fixture position outside the local map-41 diagnostic area')
    suffix = secrets.token_hex(6)
    username, name = 'u04probe' + suffix, 'U04' + suffix
    password = secrets.token_urlsafe(12)
    password_hash = '*' + hashlib.sha1(hashlib.sha1(password.encode()).digest()).hexdigest().upper()
    result = db.sql(f"""
START TRANSACTION;
INSERT INTO {db.account}.account(login,password,social_id,email,create_time,status,is_testor,empire,name_checked)
VALUES('{username}','{password_hash}','0000000000000','',NOW(),'BLOCK',1,3,1);
SET @aid=LAST_INSERT_ID(), @ar=ROW_COUNT();
INSERT INTO {db.player}.player(account_id,name,job,x,y,z,map_index,exit_x,exit_y,exit_map_index,hp,mp,stamina,level,st,ht,dx,iq,gold,skill_group)
VALUES(@aid,'{name}',0,{x},{y},0,41,{x},{y},41,3000,500,800,20,40,40,20,10,0,1);
SET @pid=LAST_INSERT_ID(), @pr=ROW_COUNT();
COMMIT;
SELECT @aid,@pid,@ar,@pr;
""")
    account_id, player_id, *affected = map(int, result.split())
    if affected != [1, 1]:
        raise RuntimeError('Fixture INSERT affected-row mismatch')
    print(f'Dedicated fixture created: account_id={account_id}, player_id={player_id}', flush=True)
    return dict(account_id=account_id, player_id=player_id, username=username, password=password)


def seed_systems(db, fixture):
    # Called only after verified isolation, before account activation/world entry.
    library = ctypes.CDLL(str(ROOT / 'build/secure-native/Release/rokin2_crypto.dll'))
    emit = library.rokin_test_world_packet
    emit.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_int)
    emit.restype = ctypes.c_int
    buffer = ctypes.create_string_buffer(4096)
    size = emit(15, buffer, len(buffer))
    maximum = int(db.sql(f"SELECT CHARACTER_MAXIMUM_LENGTH FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='{db.player}' AND TABLE_NAME='player' AND COLUMN_NAME='skill_level';"))
    if not 0 < size <= maximum:
        raise RuntimeError('Production skill blob does not fit the fixture schema')
    player_id, account_id = fixture['player_id'], fixture['account_id']
    item_id = 1_000_000 + player_id * 2  # Explicit fixture IDs; INSERT collisions fail closed.
    affected = db.sql(f"""
START TRANSACTION;
INSERT INTO {db.player}.item(id,owner_id,window,pos,count,vnum,socket1)
VALUES({item_id},{player_id},'DRAGON_SOUL_INVENTORY',256,1,1205000,1),
      ({item_id+1},{player_id},'DRAGON_SOUL_INVENTORY',0,1,205001,0);
SET @items=ROW_COUNT();
UPDATE {db.player}.player SET skill_level=UNHEX('{buffer.raw[:size].hex()}')
WHERE id={player_id} AND account_id={account_id};
SET @skills=ROW_COUNT(); COMMIT; SELECT @items,@skills;
""")
    if affected.split() != ['2', '1']:
        raise RuntimeError('Fixture seed affected-row mismatch')
    fixture['seal_item_id'] = item_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pair', action='store_true')
    parser.add_argument('--systems', action='store_true')
    parser.add_argument('--db-port', type=int, default=3307)
    parser.add_argument('--account-db', default='account')
    parser.add_argument('--player-db', default='player')
    parser.add_argument('--db-user', default='root')
    parser.add_argument('--mysql', type=Path, default=MYSQL)
    parser.add_argument('--instance-manifest', type=Path)
    parser.add_argument('--auth-port', type=int, default=21000)
    parser.add_argument('--game-port', type=int, default=21011)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command
    if command[:1] == ['--']:
        command.pop(0)
    if not command:
        raise RuntimeError('Pass the live probe executable command')
    if not all(1 <= port <= 65535 for port in (args.auth_port, args.game_port)):
        raise ValueError('Invalid auth/game port')
    db = FixtureDatabase(args.db_port, args.account_db, args.player_db, args.db_user,
                         args.mysql, args.instance_manifest)
    db.verify_isolated()  # Read-only identity probe MUST precede every fixture write.
    fixtures = []
    environment = os.environ.copy()
    environment['ROKIN_LIVE_RUN_ID'] = secrets.token_hex(12)
    evidence_dir = ROOT / 'build/unity-live/runs' / environment['ROKIN_LIVE_RUN_ID']
    evidence_dir.mkdir(parents=True, exist_ok=False)
    environment['ROKIN_LIVE_EVIDENCE_DIR'] = str(evidence_dir)
    environment['ROKIN_LIVE_AUTH_PORT'] = str(args.auth_port)
    environment['ROKIN_LIVE_GAME_PORT'] = str(args.game_port)
    if args.systems:
        if not args.pair:
            raise ValueError('System acceptance requires --pair')
        environment['ROKIN_LIVE_SYSTEMS'] = '1'
        rules = (ROOT / 'm2dev-server-src/src/common/emblem_rules.h').read_text(encoding='utf-8')
        start = int(re.search(r'TempoWindowStart\[3\]\s*=\s*\{\s*(\d+)', rules)[1])
        width = int(re.search(r'TempoWindowMs\s*=\s*(\d+)', rules)[1])
        environment['ROKIN_LIVE_TEMPO_CENTER_MS'] = str(start + width//2)
    try:
        for index in range(2 if args.pair else 1):
            fixture = create_fixture(db, index * 150)
            fixtures.append(fixture)
            account_id, player_id, username = fixture['account_id'], fixture['player_id'], fixture['username']
            # player_index is Aria here; keep the account blocked until its
            # non-transactional character index is checked too.
            indexed = db.sql(f"INSERT INTO {db.player}.player_index(id,pid1,empire) VALUES({account_id},{player_id},3); SELECT ROW_COUNT();")
            if indexed != '1':
                raise RuntimeError('Fixture character-index INSERT mismatch')
            if args.systems and index == 0:
                seed_systems(db, fixture)
            prefix = 'ROKIN_LIVE_' if index == 0 else 'ROKIN_LIVE_OBSERVER_'
            environment[prefix+'USER'] = username
            environment[prefix+'PASSWORD'] = fixture['password']
        for fixture in fixtures:
            account_id, username = fixture['account_id'], fixture['username']
            enabled = db.sql(f"UPDATE {db.account}.account SET status='OK' WHERE id={account_id} AND login='{username}' AND status='BLOCK' AND is_testor=1; SELECT ROW_COUNT();")
            if enabled != '1':
                raise RuntimeError('Fixture activation affected-row mismatch')
        (evidence_dir / 'fixtures.json').write_text(json.dumps([
            {key: value for key, value in fixture.items() if key != 'password'} for fixture in fixtures
        ], indent=2), encoding='utf-8')
        return run_child(command, environment)
    finally:
        environment.pop('ROKIN_LIVE_PASSWORD', None)
        environment.pop('ROKIN_LIVE_OBSERVER_PASSWORD', None)
        failures = []
        for fixture in fixtures:
            fixture['password'] = ''
            account_id, username = fixture['account_id'], fixture['username']
            try:
                db.verify_isolated()  # Refuse cleanup writes if the endpoint was replaced.
                blocked = db.sql(f"UPDATE {db.account}.account SET status='BLOCK' WHERE id={account_id} AND login='{username}' AND is_testor=1; SELECT COUNT(*) FROM {db.account}.account WHERE id={account_id} AND login='{username}' AND is_testor=1 AND status='BLOCK';")
                if blocked != '1':
                    raise RuntimeError('Fixture block verification failed')
                print(f'Dedicated fixture blocked: account_id={account_id}; existing accounts unchanged', flush=True)
            except RuntimeError:
                failures.append(account_id)
        if failures:
            raise RuntimeError(f'Fixture accounts require manual blocking: {failures}')


if __name__ == '__main__':
    raise SystemExit(main())
