"""Create/block a dedicated local fixture; never alter an existing account.

Plaintext credentials live only in this process/child environment. This script
does not run migrations, reset schemas, grant GM rights or touch existing items.
"""
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
MYSQL = Path('C:/Program Files/MariaDB 13.0/bin/mariadb.exe')


def run_child(command, environment):
    result = subprocess.run(command, cwd=ROOT, env=environment, timeout=180)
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
    except (OSError, ValueError, TypeError):
        passed = False
    if not passed:
        print('Live acceptance FAILED; process exit 0 is not a pass.', flush=True)
        return 1
    return 0


def sql(statement):
    process = subprocess.run([str(MYSQL), '--no-defaults', '--protocol=TCP',
        '--host=127.0.0.1', '--port=3306', '--user=root', '--connect-timeout=5',
        '-N', '-B'], input=statement, capture_output=True, text=True)
    if process.returncode:
        # SQL diagnostics can contain the statement/hash; never print them.
        raise RuntimeError(f'Local fixture SQL failed (exit {process.returncode})')
    return process.stdout.strip()


def create_fixture(offset=0):
    x = int(os.environ.get('ROKIN_LIVE_SPAWN_X', '957650')) + offset
    y = int(os.environ.get('ROKIN_LIVE_SPAWN_Y', '247350'))
    if not (952650 <= x <= 962650 and 242350 <= y <= 252350):
        raise RuntimeError('Fixture position outside the local map-41 diagnostic area')
    suffix = secrets.token_hex(6)
    username, name = 'u04probe' + suffix, 'U04' + suffix
    password = secrets.token_urlsafe(12)
    password_hash = '*' + hashlib.sha1(hashlib.sha1(password.encode()).digest()).hexdigest().upper()
    result = sql(f"""
START TRANSACTION;
INSERT INTO account.account(login,password,social_id,email,create_time,status,is_testor,empire,name_checked)
VALUES('{username}','{password_hash}','0000000000000','',NOW(),'BLOCK',1,3,1);
SET @aid=LAST_INSERT_ID(), @ar=ROW_COUNT();
INSERT INTO player.player(account_id,name,job,x,y,z,map_index,exit_x,exit_y,exit_map_index,hp,mp,stamina,level,st,ht,dx,iq,gold,skill_group)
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


def main():
    command = sys.argv[1:]
    pair = bool(command and command[0] == '--pair')
    if pair:
        command.pop(0)
    if not command:
        raise RuntimeError('Pass the live probe executable command')
    fixtures = []
    environment = os.environ.copy()
    environment['ROKIN_LIVE_RUN_ID'] = secrets.token_hex(12)
    evidence_dir = ROOT / 'build/unity-live/runs' / environment['ROKIN_LIVE_RUN_ID']
    evidence_dir.mkdir(parents=True, exist_ok=False)
    environment['ROKIN_LIVE_EVIDENCE_DIR'] = str(evidence_dir)
    try:
        for index in range(2 if pair else 1):
            fixture = create_fixture(index * 150)
            fixtures.append(fixture)
            account_id, player_id, username = fixture['account_id'], fixture['player_id'], fixture['username']
            # player_index is Aria here; keep the account blocked until its
            # non-transactional character index is checked too.
            indexed = sql(f"INSERT INTO player.player_index(id,pid1,empire) VALUES({account_id},{player_id},3); SELECT ROW_COUNT();")
            if indexed != '1':
                raise RuntimeError('Fixture character-index INSERT mismatch')
            prefix = 'ROKIN_LIVE_' if index == 0 else 'ROKIN_LIVE_OBSERVER_'
            environment[prefix+'USER'] = username
            environment[prefix+'PASSWORD'] = fixture['password']
        for fixture in fixtures:
            account_id, username = fixture['account_id'], fixture['username']
            enabled = sql(f"UPDATE account.account SET status='OK' WHERE id={account_id} AND login='{username}' AND status='BLOCK' AND is_testor=1; SELECT ROW_COUNT();")
            if enabled != '1':
                raise RuntimeError('Fixture activation affected-row mismatch')
        return run_child(command, environment)
    finally:
        environment.pop('ROKIN_LIVE_PASSWORD', None)
        environment.pop('ROKIN_LIVE_OBSERVER_PASSWORD', None)
        failures = []
        for fixture in fixtures:
            fixture['password'] = ''
            account_id, username = fixture['account_id'], fixture['username']
            try:
                blocked = sql(f"UPDATE account.account SET status='BLOCK' WHERE id={account_id} AND login='{username}' AND is_testor=1; SELECT COUNT(*) FROM account.account WHERE id={account_id} AND login='{username}' AND is_testor=1 AND status='BLOCK';")
                if blocked != '1':
                    raise RuntimeError('Fixture block verification failed')
                print(f'Dedicated fixture blocked: account_id={account_id}; existing accounts unchanged', flush=True)
            except RuntimeError:
                failures.append(account_id)
        if failures:
            raise RuntimeError(f'Fixture accounts require manual blocking: {failures}')


if __name__ == '__main__':
    raise SystemExit(main())
