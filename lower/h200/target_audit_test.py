"""Checks for the positive-only auditor and its append-only progress stream."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from run import write
from target_audit import announcements,audit,watch


class AuditTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.log=self.root/'search.log'
        self.done=self.root/'search.rc'

    def test_split_line_and_final_drain(self):
        self.assertEqual(announcements(self.log,0,False),(0,[]))
        first=b'start 1112 23\n'
        self.log.write_bytes(first+b'supplied 11')
        offset,ids=announcements(self.log,0,False)
        self.assertEqual((offset,ids),(len(first),[]))
        with self.log.open('ab') as f:
            f.write(b'12 23 200 4351\nsupplied 1175 23 0 4351')
        offset,ids=announcements(self.log,offset,False)
        self.assertEqual(ids,[1112])
        end,ids=announcements(self.log,offset,True)
        self.assertEqual(ids,[1175])
        self.assertEqual(announcements(self.log,end,True),(end,[]))

    def test_racing_exit(self):
        self.log.write_text('supplied 1175 23 18 4351\n')
        def finish(_):
            with self.log.open('a') as f:
                f.write('supplied 1175 23 18 4351\nsupplied 1225 23 22 4351\n')
            self.done.write_text('0')
        with patch('target_audit.time.sleep',side_effect=finish),patch('target_audit.audit') as check:
            watch(self.root,self.log,self.done)
            self.assertEqual(sorted(x.args[1] for x in check.call_args_list),[1175,1225])

    def test_error_propagates(self):
        self.log.write_text('supplied 1175 23 18 4351\n')
        self.done.write_text('0')
        with patch('target_audit.audit',side_effect=ValueError('bad word')):
            with self.assertRaisesRegex(ValueError,'bad word'):
                watch(self.root,self.log,self.done)

    def test_mixed_body_rejected(self):
        for kind,base in [('pilot','01'),('search','02')]:
            d=self.root/kind/'axis1175.23'
            d.mkdir(parents=True)
            write(d/'plan.json',dict(base=base))
            write(d/'0000000.json',{})
        with self.assertRaisesRegex(ValueError,'mixed family'):
            audit(self.root,1175)


if __name__=='__main__':
    unittest.main()
