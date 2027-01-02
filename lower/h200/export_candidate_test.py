"""Small offline checks for conservative candidate export."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import export_candidate as exp
from run import encode, sha


class CandidateTests(unittest.TestCase):
    def setup_search(self, root, shards=1):
        folder = root / 'axis1161.23'
        folder.mkdir()
        base = exp.catalogue_bases()[1161]
        plan = {
            'base': base, 'depth': 23, 'orbit': True, 'shards': shards
        }
        (folder / 'plan.json').write_bytes(encode(dict(body=plan, sha256=sha(encode(plan)))))
        for j in range(shards):
            exp.receipt(folder, j).touch()
        return folder, base

    def test_incomplete_receipts_rejected(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.setup_search(root, 2)
            with patch.object(exp, 'validate'), patch.object(
                    exp, 'load_rows', return_value=({0}, {})):
                with self.assertRaisesRegex(ValueError, 'incomplete'):
                    exp.candidate(1161, root)

    def test_missing_is_only_a_legal_lead(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, base = self.setup_search(root)
            state = exp.play(exp.solved, exp.parse(base))
            keys = {c.hex() for c in exp.corner_tree()}
            with patch.object(exp, 'validate'), patch.object(
                    exp, 'load_rows', return_value=({0}, {})), patch.object(
                    exp, 'select', return_value={}), patch.object(
                    exp, 'supplied', return_value=[]), patch.object(
                    exp, 'close_corners', return_value=keys - {state[:24].hex()}):
                result = exp.candidate(1161, root)
            self.assertEqual(result['state_hex'], state.hex())
            self.assertFalse(result['negative_certified'])
            self.assertEqual(result['status'], 'uncertified_search_lead')
            self.assertEqual(exp.play(exp.solved, result['legal_path']), state)

    def test_complete_positive_has_no_negative_claim(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.setup_search(root)
            keys = {c.hex() for c in exp.corner_tree()}
            with patch.object(exp, 'validate'), patch.object(
                    exp, 'load_rows', return_value=({0}, {})), patch.object(
                    exp, 'select', return_value={}), patch.object(
                    exp, 'supplied', return_value=[]), patch.object(
                    exp, 'close_corners', return_value=keys):
                result = exp.candidate(1161, root)
            self.assertEqual(result['status'], 'positive_coverage')
            self.assertNotIn('state_hex', result)


if __name__ == '__main__':
    unittest.main()
