"""Local queue checks. An index line by itself cannot retire a family."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from remaining_targets import RESULTS,remaining


class RemainingTest(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.index=self.root/'completed.tsv'
        self.index.write_text('family\tmax_supplied\tevidence\n')
        (self.root/'index.tsv').write_text('family\torbit\tbody\n')
        (self.root/'target-ledgers').mkdir()

    def check_jobs(self,ids):
        return remaining(ids,self.root,self.root)

    def test_keep_order(self):
        jobs=[1183,1134,1177,1161]
        self.assertEqual(self.check_jobs(jobs),jobs)
        for bad in ([1134,1134],[0],['1134'],[True],[]):
            with self.assertRaises(ValueError): self.check_jobs(bad)

    def test_wrong_family(self):
        self.index.write_text('family\tmax_supplied\tevidence\n1134\t23\ttarget-ledgers/1134.txt.gz\n')
        dest=self.root/'target-ledgers/1134.txt.gz'
        with self.assertRaises(FileNotFoundError): self.check_jobs([1134])
        dest.write_bytes((RESULTS/'target-ledgers/1232.txt.gz').read_bytes())
        with self.assertRaisesRegex(ValueError,'body mismatch'): self.check_jobs([1134])
        dest.write_bytes((RESULTS/'target-ledgers/1134.txt.gz').read_bytes())
        self.assertEqual(self.check_jobs([1161,1134,1167]),[1161,1167])

    def test_unknown_path(self):
        self.index.write_text('family\tmax_supplied\tevidence\n1134\t23\t../early.txt.gz\n')
        with self.assertRaisesRegex(ValueError,'unknown evidence'): self.check_jobs([1134])


if __name__=='__main__':
    unittest.main()
