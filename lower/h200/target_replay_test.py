"""Control the arrival order to test comparison bookkeeping separately from replay."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from run import prefix_count,receipt,write
import target_replay as replay


class ReplayTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.pilot=self.root/'pilot'
        self.src=self.root/'axis31.23'
        self.src.mkdir()
        plan=dict(base='-',depth=23,split=4,orbit=True,pair=False)
        plan['shards']=prefix_count(plan)
        write(self.src/'plan.json',plan)
        (self.pilot/'axis31.22').mkdir(parents=True)
        (self.pilot/'axis31.22/plan.json').touch()
        self.base={str(i):[1] for i in range(11517)}
        self.hits={2:{'x':[0,'11']},1:{'x':[0,'22'],'y':[0,'31']},
                   0:{'x':[0,'-'],'z':[0,'4']}}
        for i,data in self.hits.items(): write(receipt(self.src,i),data)
        self.inputs=[]
        def assemble(i,base,rows):
            self.inputs.extend(rows)
            return b'',(i,None,None,11520)
        patches=patch.multiple(replay,load_rows=lambda *_:(set(),self.base),
            close_corners=lambda _,keys:set(keys),reduced=lambda _:([2,1,0],),
            check_receipt=lambda plan,i,r,root:r,extra_words=lambda *_:[('z',[5])],
            assemble=assemble)
        patches.start()
        self.addCleanup(patches.stop)

    def compare(self,bank=b'word'):
        return replay.compare(31,'-',self.root,self.pilot,bank)

    def test_stop_freezes_earlier_words(self):
        self.assertEqual(self.compare(),(3,2))
        # Lower shard 1 wins the length tie despite arriving second.
        # The even shorter word in late shard 0 must not leak into the ledger.
        self.assertEqual(dict(self.inputs),dict(self.base,x=[2,2],y=[3,1],z=[5]))

    def test_no_bank(self):
        self.assertEqual(self.compare(None),(3,3))
        self.assertEqual(dict(self.inputs),dict(self.base,x=[],y=[3,1],z=[4]))

    def test_zero_openings(self):
        self.base.update(x=[1],y=[3])
        self.assertEqual(self.compare(),(3,0))
        self.assertEqual(dict(self.inputs),dict(self.base,z=[5]))

    def test_gap_after_early_stop(self):
        receipt(self.src,0).unlink()
        with self.assertRaisesRegex(ValueError,'missing baseline'): self.compare()
        self.assertFalse(self.inputs)

    def test_late_checksum_failure(self):
        receipt(self.src,0).write_text('{"body":{}}')
        with self.assertRaisesRegex(ValueError,'checksum'): self.compare()
        self.assertFalse(self.inputs)


if __name__=='__main__':
    unittest.main()
