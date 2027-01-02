"""Compare the low-overhead target reader and replay routines with the originals."""
import io
from itertools import product
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

from audit_rows import native_end,physical_maps,physical_play
from model import identity,solved,play,step,frames,undo
from positive import convert,stickers32
from run import (check_receipt,encode,execute_shard,preceding,prefix_count,read,receipt,sha)
from target_stream import execute_target,forward,positive_hits


class StreamTest(unittest.TestCase):
    def setUp(self):
        self.plan=p=dict(orbit=True,pair=False,split=4,depth=23,radius=11,base='-')
        p['shards']=prefix_count(p)
        self.header=f"begin 0 0 1 {p['shards']}\n"
        self.hit=f'merged 0 - 3 {solved[:24].hex()}\n'
        self.levels=[preceding(p,1,j) for j in range(8)]+[0]*11
        self.footer='done 0 3 '+' '.join(map(str,self.levels))+'\n'

    def exercise(self,fn,text):
        proc=SimpleNamespace(stdin=io.StringIO(),stdout=io.StringIO(text))
        with tempfile.TemporaryDirectory() as d,redirect_stdout(io.StringIO()):
            args=SimpleNamespace(dir=Path(d),merge=True,replay=False)
            path=receipt(args.dir,0)
            try:
                rec=fn(proc,args,self.plan,solved,0,0)
            except Exception:
                self.assertFalse(path.exists())
                raise
            self.assertEqual(rec,read(path))
            self.assertEqual(proc.stdin.getvalue(),'0\n')
            check_receipt(self.plan,0,rec,solved)
            return path.read_bytes()

    def test_same_bytes_and_counts(self):
        for txt in [self.header+self.hit+self.footer,
                    self.header+self.footer.replace('done 0 3 ','done 0 0 ')]:
            self.assertEqual(self.exercise(execute_target,txt),self.exercise(execute_shard,txt))

    def test_reject_before_write(self):
        h,m,f=self.header,self.hit,self.footer
        for txt in [h+m,h+m+f[:-1],h+m+m+f,h+m.replace(' - ',' 8 ')+f,
                    h+m.replace(' 3 ',' 0 ')+f,h+m.replace('merged 0','merged 1')+f,
                    h+m.replace(solved[:24].hex(),'ff'*24)+f,h+m+f.replace('done 0','done 1'),
                    h.replace(' 0 0 1 ',' 0 0 2 ')+m+f,h+m+f.replace('done 0 3 1 ','done 0 3 0 '),
                    h+m+f.replace('done 0 3 ','done 0 4 '),h+m+f[:-2]+'1\n',
                    h+m+f[:-2]+'-1\n',h+m+f[:-2]]:
            with self.subTest(txt=txt),self.assertRaises(ValueError):
                self.exercise(execute_target,txt)

    def test_positive_ledger_against_regular_receipt_check(self):
        key=solved[:24].hex()
        for depth,radius in ((22,9),(22,11),(23,10),(23,11)):
            p=dict(self.plan,depth=depth,radius=radius)
            n=depth-radius-p['split']
            levels=[preceding(p,1,k) for k in range(n)]+[0]*radius
            valid=dict(plan=sha(encode(p)),shard=0,begin=[0,1,p['shards']],
                       count=1,expanded=levels,hits={key:[0,'-']})
            for rec in [valid,dict(valid,hits={},count=0)]:
                self.assertEqual(positive_hits(p,0,rec,solved),check_receipt(p,0,rec,solved))
            broken=[dict(valid,extra=1),dict(valid,plan='wrong'),dict(valid,shard=1),
                    dict(valid,begin=[0,2,p['shards']]),dict(valid,expanded=levels[:-1]),
                    dict(valid,count=0),dict(valid,count=True),dict(valid,hits={}),
                    dict(valid,hits={key:[0,'0']}),dict(valid,hits={key:[12,'-']}),
                    dict(valid,hits={'00'*24:[0,'-']})]
            for j in range(len(levels)):
                damaged=levels.copy()
                damaged[j]=damaged[j]+1 if j<n else 16*levels[j-1]+1
                broken.append(dict(valid,expanded=damaged))
            for row in broken:
                for check in (check_receipt,positive_hits):
                    with self.assertRaises(ValueError): check(p,0,row,solved)

    def test_every_forward_triple_on_distinct_sites(self):
        for word in product(range(16),repeat=3):
            self.assertEqual(forward(identity,bytes(word)),play(identity,word))

    def test_reject_malformed_words_before_fast_decode(self):
        for raw in ('A','F','g','０','+0','--','0a-','0'*24):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                self.exercise(execute_target,self.header+self.hit.replace(' - ',f' {raw} ')+self.footer)

    def test_native_and_sticker_equivalence(self):
        rng=random.Random(997)
        geo=physical_maps()
        physical={convert.move(name):p for name,p in stickers32.moves().items()}
        for d in range(25):
            for _ in range(40):
                w=rng.choices(range(16),k=d)
                x=rng.choice(frames)
                s=stickers32.SOLVED
                for m in w: s=step(s,physical[m])
                self.assertEqual(physical_play(stickers32.SOLVED,w,geo),s)
                self.assertEqual(physical_play(s,undo(w),geo),stickers32.SOLVED)
                self.assertEqual(native_end(x,w),play(x,w))
                self.assertEqual(forward(x,w),play(x,w))
                self.assertEqual(convert.project(s),native_end(solved,w))


if __name__=='__main__':
    unittest.main()
