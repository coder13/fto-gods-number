"""No GPU required. Validate online ordering, coverage and conservative fallback."""
import contextlib
import io
import unittest
from random import Random
from adaptive_order import Adaptive,Feedback,WINDOW,features,propose,work_to_cover
from campaign import schedule
from model import corner_tree,close_corners
from run import preceding,ways


class OrderTest(unittest.TestCase):
    def test_cost(self):
        # Compare to the engine receipt checker's independent ordinal count.
        plan=dict(base='-',orbit=True,pair=False,split=4)
        for idx in range(0,ways(-1,3),17):
            self.assertEqual(features(idx)[1],
                             preceding(plan,idx+1,7)-preceding(plan,idx,7))

    def test_orders(self):
        rng=Random(93)
        for size in [1,23,96,97,191,192,289,4351]:
            ids=sorted(rng.sample(range(5376),size))
            order=schedule(size)
            shallow={k:rng.randrange(100) for k in ids[::19]}
            fb=Feedback()
            for start in (True,False):
                fb.history[8,start].extend([(100,60)]*6)
            a=Adaptive(ids,order,'-',set(),fb,1245,8,shallow)
            got=[]
            with contextlib.redirect_stdout(io.StringIO()):
                for j in a:
                    got.append(j)
                    a.observe(ids[j],{})
            self.assertEqual(sorted(got),list(range(size)))
            for k in range(0,size,WINDOW):
                self.assertEqual(set(got[k:k+WINDOW]),set(order[k:k+WINDOW]))

    def test_shadow_replay(self):
        ids=list(range(192))
        sequence=schedule(len(ids))
        rows=[x.hex() for x in list(corner_tree())[:60]]
        hits={i:set(rows[:i%41]) for i in ids}
        for policy in (True,False):
            fb=Feedback()
            if policy:
                fb.history[8,True].extend([(100,30)]*6)
            actual=set()
            a=Adaptive(ids,sequence,'-',actual,fb,42,8,{3:100})
            ran=[]
            with contextlib.redirect_stdout(io.StringIO()):
                for j in a:
                    ran.append(j)
                    a.observe(j,hits[j])
                    actual.update(close_corners('-',hits[j]-actual))
            self.assertEqual(actual,close_corners('-',set(rows[:40])))
            if policy: self.assertNotEqual(ran,sequence)
            else: self.assertEqual(ran,sequence)
            self.assertTrue(fb.history[8,True])
            self.assertFalse(fb.history[8,False])

    def test_stop_exactly_on_last_observation(self):
        # Mirrors the worker breaking without ever resuming the iterator.
        hit=next(iter(corner_tree())).hex()
        for use in (False,True):
            for stop in (WINDOW-1,WINDOW,WINDOW+1):
                fb=Feedback()
                key=8,True
                if use: fb.history[key].extend([(100,60)]*6)
                before=len(fb.history[key])
                ids=list(range(WINDOW+3))
                base=schedule(len(ids))
                a=Adaptive(ids,base,'-',set(),fb,1175,8,{base[7]:100})
                log=io.StringIO()
                with contextlib.redirect_stdout(log):
                    for k,j in enumerate(a,1):
                        a.observe(j,{hit})
                        if k==stop: break
                self.assertEqual(len(fb.history[key])-before,int(stop>=WINDOW))
                self.assertEqual(log.getvalue().count('ordering '),int(stop>=WINDOW))
                if stop>=WINDOW:
                    first=base[7]
                    self.assertEqual(fb.history[key][-1],
                                     (features(base[0])[1],features(first)[1]))
                self.assertFalse(fb.history[8,False])

    def test_no_future_information(self):
        data={}
        gen=propose(list(range(96)),data,{19:1})
        self.assertEqual(next(gen),19)
        with self.assertRaises(KeyError): next(gen)
        self.assertEqual(work_to_cover([1,2],{1:{1},2:{1}}),features(1)[1])

    def test_reversion(self):
        fb=Feedback()
        key=8,True
        fb.history[key].extend([(100,50)]*5)
        self.assertFalse(fb.choose(key))
        fb.history[key].append((100,50))
        self.assertTrue(fb.choose(key))
        fb.history[key].extend([(50,100)]*6)
        self.assertFalse(fb.choose(key))
        self.assertFalse(fb.choose((12,True)))

    def test_missing_observation(self):
        a=Adaptive([30,31],[0,1],'-',set(),Feedback(),31,8,{})
        with self.assertRaisesRegex(ValueError,'missing observation'): list(a)


if __name__=='__main__':
    unittest.main()
