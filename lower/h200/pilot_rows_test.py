"""Verify that a target restart can reuse only unchanged checked receipts."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from model import solved
from pilot_rows import load_rows,resume_hits
from run import encode,preceding,prefix_count,receipt,sha,write


class ResumeTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        p=dict(orbit=True,pair=False,split=4,depth=23,radius=11,base='-')
        p['shards']=prefix_count(p)
        write(self.root/'plan.json',p)
        self.path=receipt(self.root,0)
        self.rec=dict(plan=sha(encode(p)),shard=0,begin=[0,1,p['shards']],count=1,
                      hits={solved[:24].hex():[0,'-']},
                      expanded=[preceding(p,1,j) for j in range(8)]+[0]*11)

    def test_unchanged_only(self):
        checked,sizes={},{}
        write(self.path,self.rec)
        indices,words=load_rows(self.root,'-',23,checked=checked,sizes=sizes)
        self.assertEqual(sizes,{0:1})
        self.assertEqual(set(checked),indices)
        self.assertEqual(set(words),set(self.rec['hits']))
        self.assertEqual(resume_hits(self.path,checked[0]),self.rec['hits'])
        self.path.unlink()
        write(self.path,dict(self.rec,count=2))
        with self.assertRaisesRegex(ValueError,'changed checkpoint'):
            resume_hits(self.path,checked[0])
        self.path.write_text('{"body":null}')
        with self.assertRaisesRegex(ValueError,'checksum'):
            resume_hits(self.path,checked[0])

    def test_bad_receipt_never_cached(self):
        checked={}
        write(self.path,dict(self.rec,count=0))
        with self.assertRaisesRegex(ValueError,'hit count'):
            load_rows(self.root,'-',23,checked=checked)
        self.assertFalse(checked)

    def test_ledger_has_no_restart_authority(self):
        write(self.path,self.rec)
        self.assertEqual(load_rows(self.root,'-',23),load_rows(self.root,'-',23,for_ledger=True))
        for kw in ({'checked':{}},{'sizes':{}}):
            with self.assertRaisesRegex(ValueError,'ledger cannot supply'):
                load_rows(self.root,'-',23,for_ledger=True,**kw)

    def test_decoding_keeps_first_tie_and_counts_empty_as_zero(self):
        # Isolate selection across shards from the actual receipt checks.
        for i in range(4):
            write(receipt(self.root,i),{})
        def validated(plan,i,rec,root):
            return {'a':(0,['12','3','4','55'][i]),'b':(0,['3','-','3','2'][i])}
        with patch('pilot_rows.check_receipt',side_effect=validated) as check:
            indices,words=load_rows(self.root,'-',23)
        self.assertEqual(check.call_count,4)
        self.assertEqual(indices,set(range(4)))
        self.assertEqual(words,{'a':[3],'b':[]})

    def test_noncanonical_name(self):
        write(self.root/'0.json',self.rec)
        with self.assertRaisesRegex(ValueError,'noncanonical'):
            load_rows(self.root,'-',23,checked={})


if __name__=='__main__':
    unittest.main()
