"""Compare the operation bound with an exhaustive small forward tree."""
from itertools import product
import unittest

from frontier_cost import count
from model import allow
from run import ways


class CostTest(unittest.TestCase):
    def test_explicit_tree(self):
        # First filter after three turns, with an unrestricted first
        # move followed by a normal two-move tail in the orbit worker.
        p=dict(base='-',split=1,orbit=True,pair=False,depth=5,radius=2)
        tails=[(i,j) for i,j in product(range(16),repeat=2) if allow[16*i+j]]
        keep=tails[::7]
        second=[(i,j,m) for i,j in keep for m in range(16) if allow[16*j+m]]
        final=second[::9]
        actual=len(tails)+len(second)+sum(sum(allow[16*m:16*m+16]) for i,j,m in final)
        record=dict(begin=[0,1,1],expanded=[1,16,len(keep),len(final)],count=5)
        n,tested,passed,minimum,saved=count(p,record)
        self.assertEqual((n,tested,passed),(1,len(tails),len(keep)))
        self.assertLessEqual(minimum,actual)
        self.assertLessEqual(saved,actual-len(keep)-len(final)-record['count'])

    def test_bad_filter(self):
        p=dict(base='-',orbit=True,pair=False,split=4,depth=23,radius=11)
        rec=dict(begin=[0,1,ways(-1,3)],expanded=[1]*8+[10**12]+[0]*10,count=0)
        with self.assertRaisesRegex(ValueError,'first filter'): count(p,rec)
        rec['expanded'][8:10]=[1,15]
        with self.assertRaisesRegex(ValueError,'continuation'): count(p,rec)


if __name__=='__main__':
    unittest.main()
