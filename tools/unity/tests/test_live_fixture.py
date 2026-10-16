"""Acceptance must fail closed even when Windows Unity exits with code zero."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location('live_fixture', Path(__file__).parents[1] / 'live_fixture.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


class LiveEvidenceTests(unittest.TestCase):
    def check_result(self, changes=None, missing=False, exit_code=0):
        with tempfile.TemporaryDirectory() as folder:
            evidence = dict(runId='current-run', success=True, liveServer=True,
                unityPlayer=True, moveObservedByOtherClient=True,
                stopObservedByOtherClient=True, damage=1)
            evidence.update(changes or {})
            if not missing:
                Path(folder, 'live-result.json').write_text(json.dumps(evidence), encoding='utf-8')
            environment = {'ROKIN_LIVE_EVIDENCE_DIR': folder, 'ROKIN_LIVE_RUN_ID': 'current-run'}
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


if __name__ == '__main__':
    unittest.main()
