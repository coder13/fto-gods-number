"""Negative tests for the saved positive evidence and proof generator."""
import gzip
from pathlib import Path
import unittest

from emit_lean_exclusion import emit
from model import play, solved
from target_ledger import verify_family

ROOT = Path(__file__).resolve().parent / 'results/runpod-a40/target-ledgers'


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = (ROOT / '1161.txt.gz').read_bytes()
        cls.lines = gzip.decompress(cls.data).decode().splitlines()

    def test_truncated_ledger(self):
        bad = gzip.compress(('\n'.join(self.lines[:-1]) + '\n').encode(), mtime=0)
        with self.assertRaises(ValueError):
            verify_family(1161, bad)

    def test_invalid_word(self):
        lines = self.lines.copy()
        lines[1] = 'g'
        bad = gzip.compress(('\n'.join(lines) + '\n').encode(), mtime=0)
        with self.assertRaises(ValueError):
            verify_family(1161, bad)

    def test_wrong_family(self):
        with self.assertRaisesRegex(ValueError, 'body mismatch'):
            verify_family(1167, self.data)

    def test_illegal_path_rejected(self):
        with self.assertRaisesRegex(ValueError, 'illegal state'):
            emit([0], solved, 2, 'Invalid')
        self.assertIn('excluded', emit([0, 2, 1], play(solved, [0, 2, 1]), 2, 'Smoke'))


if __name__ == '__main__':
    unittest.main()
