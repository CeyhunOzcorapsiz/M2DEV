"""Acceptance must fail closed even when Windows Unity exits with code zero."""
import importlib.util
import json
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location('live_fixture', Path(__file__).parents[1] / 'live_fixture.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
bootstrap_spec = importlib.util.spec_from_file_location('prepare_test_database',
    Path(__file__).parents[1] / 'prepare_test_database.py')
bootstrap = importlib.util.module_from_spec(bootstrap_spec)
with patch.dict(sys.modules, {'live_fixture': fixture}):
    bootstrap_spec.loader.exec_module(bootstrap)
runtime_spec = importlib.util.spec_from_file_location('prepare_test_runtime',
    Path(__file__).parents[1] / 'prepare_test_runtime.py')
runtime = importlib.util.module_from_spec(runtime_spec)
with patch.dict(sys.modules, {'live_fixture': fixture}):
    runtime_spec.loader.exec_module(runtime)


class LiveEvidenceTests(unittest.TestCase):
    def check_result(self, changes=None, missing=False, exit_code=0, systems=False):
        with tempfile.TemporaryDirectory() as folder:
            evidence = dict(runId='current-run', success=True, liveServer=True,
                unityPlayer=True, moveObservedByOtherClient=True,
                stopObservedByOtherClient=True, damage=1)
            evidence.update(changes or {})
            if not missing:
                Path(folder, 'live-result.json').write_text(json.dumps(evidence), encoding='utf-8')
            environment = {'ROKIN_LIVE_EVIDENCE_DIR': folder, 'ROKIN_LIVE_RUN_ID': 'current-run'}
            if systems:
                environment['ROKIN_LIVE_SYSTEMS'] = '1'
            with patch.object(fixture.subprocess, 'run', return_value=SimpleNamespace(returncode=exit_code)):
                return fixture.run_child(['Rokin2.exe', '--rokin-live'], environment)

    def test_zero_exit_with_failed_acceptance_is_failure(self):
        self.assertEqual(1, self.check_result({'success': False}))

    def test_missing_and_stale_evidence_are_failure(self):
        self.assertEqual(1, self.check_result(missing=True))
        self.assertEqual(1, self.check_result({'runId': 'previous-run'}))

    def test_move_stop_and_damage_are_required(self):
        for changes in ({'moveObservedByOtherClient': False},
                        {'stopObservedByOtherClient': False}, {'damage': 0},
                        {'unityPlayer': False}, {'liveServer': False}):
            with self.subTest(changes=changes):
                self.assertEqual(1, self.check_result(changes))

    def test_matching_success_and_nonzero_process_exit(self):
        self.assertEqual(0, self.check_result())
        self.assertEqual(7, self.check_result(exit_code=7))

    def test_systems_cannot_pass_with_only_movement_evidence(self):
        self.assertEqual(1, self.check_result(systems=True))
        evidence = dict(fullSystems=True, sealEquipped=True, sealUnequipped=True, sealReequipped=True,
            tempoTriggered=True, wrongOwnerRejected=True, lootRemovedBoth=True, sessionCleared=True,
            relogCount=2, tempoDamage=25, lootCount=1, ownerLootDistance=100, otherLootDistance=100)
        self.assertEqual(0, self.check_result(evidence, systems=True))
        for key in evidence.keys() - {'ownerLootDistance', 'otherLootDistance'}:
            with self.subTest(key=key):
                self.assertEqual(1, self.check_result(dict(evidence, **{key: 0}), systems=True))
        for key in ('ownerLootDistance', 'otherLootDistance'):
            self.assertEqual(1, self.check_result(dict(evidence, **{key: 250}), systems=True))

    def test_systems_refuses_non_unity_probe_before_launch(self):
        with patch.object(fixture.subprocess, 'run') as child:
            with self.assertRaises(RuntimeError):
                fixture.run_child(['probe.exe'], {'ROKIN_LIVE_SYSTEMS': '1'})
            child.assert_not_called()


class DatabaseIsolationTests(unittest.TestCase):
    def test_missing_manifest_refuses_before_connection(self):
        with tempfile.TemporaryDirectory() as folder:
            db = fixture.FixtureDatabase(manifest=Path(folder) / 'missing.json')
            with patch.object(db, 'sql') as sql:
                with self.assertRaises(RuntimeError):
                    db.verify_isolated()
                sql.assert_not_called()

    def test_port_and_schema_are_not_sql_identifiers(self):
        for kwargs in ({'port': 0}, {'port': 65536}, {'account': 'account;DROP DATABASE player'},
                       {'player': 'mysql'}, {'player': '`player`'}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                fixture.FixtureDatabase(**kwargs)

    def test_manifest_must_match_port_schemas_and_managed_datadir(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(fixture, 'ROOT', Path(folder)):
            data = Path(folder) / 'build/test-instance/data'
            manifest = Path(folder) / 'instance.json'
            settings = dict(kind='rokin2-isolated-u04', port=3307, datadir=str(data),
                            account_database='fixture_account', player_database='fixture_player')
            manifest.write_text(json.dumps(settings), encoding='utf-8')
            db = fixture.FixtureDatabase(account='fixture_account', player='fixture_player', manifest=manifest)
            with patch.object(db, 'sql', return_value=f'3307\t{data}'):
                db.verify_isolated()
            for response in (f'3306\t{data}', f'3307\t{Path(folder) / "development-data"}'):
                with self.subTest(response=response), patch.object(db, 'sql', return_value=response):
                    with self.assertRaises(RuntimeError):
                        db.verify_isolated()
            db.port = 3306
            with patch.object(db, 'sql') as sql:
                with self.assertRaises(RuntimeError):
                    db.verify_isolated()
                sql.assert_not_called()

    def test_creation_uses_selected_schemas_and_starts_blocked(self):
        db = fixture.FixtureDatabase(account='fixture_account', player='fixture_player')
        with patch.object(db, 'sql', return_value='25 25 1 1') as sql:
            created = fixture.create_fixture(db)
            statement = sql.call_args.args[0]
            self.assertIn('INSERT INTO fixture_account.account', statement)
            self.assertIn('INSERT INTO fixture_player.player', statement)
            self.assertIn("'BLOCK'", statement)
            self.assertEqual(25, created['account_id'])


class BootstrapSafetyTests(unittest.TestCase):
    def test_same_source_and_target_port_is_rejected_before_creation(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(bootstrap, 'ROOT', Path(folder)):
            target = Path(folder) / 'build/isolation'
            with self.assertRaises(RuntimeError):
                bootstrap.prepare(3306, 3306, target, Path(folder))
            self.assertFalse(target.exists())

    def test_existing_directory_and_external_datadir_are_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(bootstrap, 'ROOT', Path(folder)):
            target = Path(folder) / 'build/existing'
            target.mkdir(parents=True)
            marker = target / 'keep.txt'
            marker.write_text('user data', encoding='utf-8')
            for path in (target, Path(folder) / 'outside-build'):
                with self.subTest(path=path), self.assertRaises(RuntimeError):
                    bootstrap.prepare(3306, 3307, path, Path(folder))
            self.assertEqual('user data', marker.read_text(encoding='utf-8'))

    def test_personal_tables_are_not_static_data_sources(self):
        allowed = {(db, table) for db, tables in bootstrap.STATIC.items() for table in tables}
        self.assertFalse(allowed & {('account', 'account'), ('player', 'player'),
            ('player', 'item'), ('player', 'quest'), ('player', 'player_index'), ('common', 'gmlist')})


class RuntimeSafetyTests(unittest.TestCase):
    def test_isolated_runtime_replaces_both_addresses_without_touching_other_settings(self):
        source = 'PORT: 11011\nBIND_IP: 192.168.1.203\nPUBLIC_IP: 203.0.113.31\nMAP_ALLOW: 41\n'
        updated = runtime.isolated_addresses(source)
        self.assertEqual(1, updated.count('BIND_IP: 127.0.0.1'))
        self.assertEqual(1, updated.count('PUBLIC_IP: 127.0.0.1'))
        self.assertNotIn('192.168.1.203', updated)
        self.assertNotIn('203.0.113.31', updated)
        self.assertIn('PORT: 11011\n', updated)
        self.assertIn('MAP_ALLOW: 41\n', updated)
        self.assertEqual(updated, runtime.isolated_addresses(updated))

    def test_private_config_rewrite_requires_exactly_one_key(self):
        self.assertEqual('SQL_PLAYER = test', runtime.replace('SQL_PLAYER = old', 'SQL_PLAYER', 'test', '='))
        for config in ('OTHER = value', 'SQL_PLAYER = old\nSQL_PLAYER = other'):
            with self.subTest(config=config), self.assertRaises(RuntimeError):
                runtime.replace(config, 'SQL_PLAYER', 'test', '=')

    def test_existing_runtime_cannot_modify_sql_or_files(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(runtime, 'ROOT', Path(folder)):
            target = Path(folder) / 'build/runtime'
            target.mkdir(parents=True)
            with patch.object(runtime, 'FixtureDatabase') as database:
                with self.assertRaises(RuntimeError):
                    runtime.prepare(Path(folder), target)
                database.return_value.sql.assert_not_called()

    def test_controlled_drop_edits_are_refused_outside_build(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(runtime, 'ROOT', Path(folder)):
            with self.assertRaises(RuntimeError):
                runtime.acceptance_assets(Path(folder) / 'installed-server')


if __name__ == '__main__':
    unittest.main()
