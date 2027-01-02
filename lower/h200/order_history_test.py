"""Offline cross-batch tests. Only synthetic history is stored in temp dirs."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from adaptive_order import Feedback
from order_history import orders,pack,record,remember
from run import read,write


class HistoryTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.cache=self.root/'cache'
        self.bodies=[None]*1438
        for i,s in orders().items(): self.bodies[i]=(None,s,None)

    def restore(self,exclude=()):
        target=self.root/'data/pilot/ordering.json'
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(pack(exclude,self.cache)['data/pilot/ordering.json'])
        fb=Feedback()
        count=fb.restore(target,self.bodies,exclude)
        return fb,count

    def test_gate_restart_and_cold_cohort(self):
        for i in range(1112,1118):
            record(i,[[0,1000,600]],self.cache)
        fb,n=self.restore()
        self.assertEqual(n,6)
        self.assertTrue(fb.choose((8,True)))
        self.assertFalse(fb.choose((12,True)))
        self.assertFalse(fb.choose((8,False)))
        fb,n=self.restore([1112])
        self.assertEqual(n,5)
        self.assertFalse(fb.choose((8,True)))
        for i in range(1118,1158):
            record(i,[[0,500,900]],self.cache)
        fb,n=self.restore()
        self.assertLessEqual(n,32)
        self.assertFalse(fb.choose((8,True)))

    def test_require_audit_and_complete_window(self):
        log=self.root/'search.log'
        log.write_text('ordering 1175 0 baseline 123 105\nsupplied 1175 23 160 4351\n'
                       'ordering 1225 0 baseline 123 111\nsupplied 1225 23 46 4351\n'
                       'ordering 1145 0 baseline 424 111\n')
        jobs=[1175,1225,1145]
        self.assertEqual(remember(self.root,jobs,self.cache),0)
        (self.root/'audit.log').write_text(''.join(
            f'audited {i} verified 11520 distinct positions, supplied lengths []\n' for i in jobs))
        self.assertEqual(remember(self.root,jobs,self.cache),1)
        self.assertEqual(remember(self.root,jobs,self.cache),0)
        self.assertEqual(read(self.cache/'1175.json')['rows'],[[0,123,105]])
        self.assertFalse((self.cache/'1225.json').exists())
        self.assertFalse((self.cache/'1145.json').exists())

    def test_bad_cache_and_mixed_family(self):
        record(1175,[[0,111,101]],self.cache)
        (self.cache/'1175.json').write_bytes(b'{')
        write(self.cache/'1225.json',dict(version='order-v1',family=1149,rows=[[0,9,8]]))
        self.assertEqual(pack([],self.cache),{})
        for bad in [[[1,1,1]],[[0,2,1],[0,3,1]],[[0,0,100]],[[0,100,-1]]]:
            with self.assertRaises(ValueError): record(1179,bad,self.cache)


if __name__=='__main__':
    unittest.main()
