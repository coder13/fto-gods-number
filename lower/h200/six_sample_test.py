"""Positive evidence should reject damage even when IDs and lengths look valid."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from six_sample import replay,lifted,model
from six_witnesses import BANK
from order_six import audit


class SampleEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.path=Path(cls.tmp.name)/'corrupt'
        cls.edges,cls.cs=model(Path(cls.tmp.name))
        cls.q=[None]*36
        for name in ['sample33','eight33-b']:
            i,x,_=(BANK/name/'words.tsv').read_text().split()
            cls.q[int(i)]=bytes.fromhex(x)
        cls.raw=(BANK/'sample33'/'matches').read_text().splitlines()

    def reject(self,lines):
        self.path.write_text(''.join(l+'\n' for l in lines))
        with self.assertRaises(ValueError):
            replay(self.path,9,self.q,[34,35],self.edges,self.cs)

    def test_wrong_id(self):
        self.reject(['34',*self.raw[1:]])

    def test_truncated_or_signed(self):
        self.reject(self.raw[:-1])
        for offset,span in [(0,len(self.edges)),(1,len(self.cs)<<48)]:
            words=self.raw[1].split()
            words[offset]=str(int(words[offset])-span)
            self.reject([self.raw[0],' '.join(words),self.raw[2]])

    def test_positive_word_must_solve(self):
        line=(BANK/'sample33'/'words.tsv').read_text().strip()
        with self.assertRaises(ValueError):audit(self.q,[line[:-1]])
        with self.assertRaises(ValueError):audit(self.q,[line,line])

    def test_lifts_and_bad_lift_id(self):
        a=lifted({34:self.q[34]})
        rows=(BANK/'eight33-b'/'matches').read_text().splitlines()
        for index in [-1,8]:
            self.path.write_text('\n'.join([f'34 {index}',*rows[1:]])+'\n')
            with self.assertRaises(ValueError):
                replay(self.path,9,self.q,[34],self.edges,self.cs,a)


    def test_half_graph_rejects_wrapped_indices(self):
        from six_half_sample import recover
        from six_half_witnesses import BANK as HALF
        rows=(HALF/'10493a'/'matches').read_text().splitlines()[:3]
        def reject(data):
            self.path.write_text('\n'.join(data))
            with self.assertRaises(ValueError):recover(10493,self.path,self.cs)
        reject([str(int(rows[0])-2),*rows[1:]])
        vals=rows[1].split()
        vals[12]=str(int(vals[12])-(len(self.cs)<<48))
        reject([rows[0],' '.join(vals),rows[2]])

    def test_body_labels_and_orbit_reuse(self):
        import gzip
        from six_collect import arrange,example,orbits,reconstruct
        from six_close import reversals
        from order_six import ROOT
        cs=self.cs
        t=example()
        q=[c+t[24:] for c in cs]
        reps=orbits(t,cs)
        self.assertEqual(len({r for r,_ in reps}),1960)
        links=reversals(t,q,reps)
        self.assertEqual(sum(i<j for i,(j,_) in links.items()),792)
        tmp=Path(self.tmp.name)
        variants=lifted({0:t})
        inverse=arrange(tmp,t,cs,variants,reps)
        from array import array
        self.assertEqual(inverse,arrange(tmp,t,cs,variants,reps,True))
        claims=array('H')
        claims.frombytes((tmp/'collect').read_bytes())
        self.assertEqual(len(claims),8*len(cs))
        self.assertEqual(len(set(claims)),1168)
        rows=gzip.decompress((ROOT/'six-body33/matches.gz').read_bytes()).decode().splitlines()
        raw=set()
        keys=set()
        for header in rows[::3]:
            ct,k=map(int,header.split())
            r,_=reps[inverse[k][ct]]
            claim=claims[k*len(cs)+ct]
            self.assertEqual(claim,min(r,links[r][0]))
            raw.add(r)
            keys.add(claim)
        self.assertEqual((len(raw),len(keys)),(1918,1153))
        self.assertEqual(raw|{links[i][0] for i in raw},keys|{links[i][0] for i in keys})
        rows=rows[:3]
        def check(lines):
            self.path.write_text('\n'.join(lines))
            return reconstruct(tmp,self.path,t,cs,self.edges,variants,reps,inverse)
        self.assertEqual(len(check(rows).splitlines()),1)
        ct,k=map(int,rows[0].split())
        for header in [f'-1 {k}',f'{len(cs)} {k}',f'{ct} 8',f'{(ct+1)%len(cs)} {k}']:
            with self.assertRaises(ValueError):check([header,*rows[1:]])
        with self.assertRaises(ValueError):check(rows+rows)
        with self.assertRaises(ValueError):check(rows[:2])


if __name__=='__main__':unittest.main()
