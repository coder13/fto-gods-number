"""Offline checks for non-destructive Runpod monitoring and copying."""
import sys
import tempfile
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch

import runpod_delta_pull as pull
import runpod_guard as guard


class SafetyTests(TestCase):
    def test_observer_never_deletes(self):
        argv = ['guard', 'abcdefgh', 'fto-trial-test', '0', '--observe-only']
        with (patch.object(guard, 'Runpod') as client,
              patch.object(guard, 'cleanup', side_effect=AssertionError('delete')),
              patch.object(guard, 'validate'), patch.object(sys, 'argv', argv)):
            client.return_value.return_value = {'pod': {
                'id': 'abcdefgh', 'name': 'fto-trial-test',
                'status': 'RUNNING', 'stopAt': 'later'}}
            self.assertEqual(guard.main(), 0)
            client.return_value.assert_called_once_with('get-pod', {'id': 'abcdefgh'})

    def test_finished_copy_can_retain_pod(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / 'jobs.json'
            manifest.write_text('[31]')
            argv = ['pull', str(manifest), 'abcdefgh', 'fto-trial-test', tmp, '--keep-pod']
            with (patch.object(pull, 'Runpod'),
                  patch.object(pull, 'copy', return_value=({}, 0, True)),
                  patch.object(pull, 'cleanup', side_effect=AssertionError('delete')),
                  patch.object(pull, 'validate'), patch.object(sys, 'argv', argv)):
                self.assertEqual(pull.main(), 0)

    def test_success_gate_rejects_partial_and_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'exitcode').write_text('0')
            (p / 'search.rc').write_text('0')
            (p / 'search.log').write_text('supplied 31 23 4\n')
            (p / 'audit.log').write_text('audited 31 verified\n')
            self.assertTrue(pull.successful_snapshot(p, [31]))
            self.assertFalse(pull.successful_snapshot(p, [31, 32]))
            (p / 'search.log').write_text('supplied 31 23 4\ncandidate 32\n')
            self.assertFalse(pull.successful_snapshot(p, [31]))


if __name__ == '__main__':
    main()
