"""Audit and reconstruct the paid-pair ledger without rerunning the search."""
import argparse,gzip,hashlib,json,random
from collections import Counter
from pathlib import Path
from time import monotonic
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_route import A,B,End
from global_checker_interleaved_fiber import inv,mul,proj
from family_wave_dual import check
from model import frames,solved,play,undo

def act(x,p):return p.translate(x+bytes(256-len(x)))

class Reader:
    def __init__(self):
        self.a,self.b=End(A),End(B)
        self.bc=[p[:24] for p in self.b.core]
        self.bi={p:i for i,p in enumerate(self.bc)}
        self.bt=[proj(p,S[1]) for p in self.b.core]
        self.ai=[p[:24] for p in self.a.core]
        self.targets=[bytes.fromhex(o['representative']) for r in json.loads(
            (ROOT/'results/global-checker-guard-selected-slices.json').read_text())['rows']
            for o in r['color_orbits']]
    def root(self,rec):
        fi,w,ca,ta,tb=rec
        w=[int(c,16) for c in w]
        x=play(frames[fi],w)
        gf=self.b.visible[x[:24]]
        g0=mul(self.bc[gf],self.ai[ca])
        return w,ca,ta,tb,inv(g0)
    def witness(self,sid,key,g,rec,budget):
        w,ca,ta,tb,gi=self.root(rec)
        cb=self.bi[mul(gi,self.bc[g])]
        cost=len(w)+self.a.depth[81*ca+ta]+self.b.depth[81*cb+tb]
        if cost>budget:return None
        word=w+self.a.path(81*ca+ta)+self.b.path(81*cb+tb)
        assert len(word)==cost
        x=play(frames[rec[0]],word)
        assert x[:24]==act(solved[:24],self.bc[g])
        assert bytes(x[i] for i in S[0])==self.targets[sid]
        assert x[24:36]+act(bytes(x[i] for i in S[1]),inv(self.bt[g]))==key
        check(x,undo(word),budget)
        return x,undo(word)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--depth',type=int,choices=(0,1),default=1)
    ap.add_argument('--samples',type=int,default=64)
    args=ap.parse_args()
    start=monotonic()
    stem=ROOT/f'results/global-checker-paid-pair-d{args.depth}-all'
    summary=json.loads(Path(str(stem)+'.json').read_text())
    reader=Reader()
    digest=hashlib.sha256();counts=Counter();prev=None;rows=0;sample=[]
    rng=random.Random(99127)
    with gzip.open(str(stem)+'.jsonl.gz','rb') as f:
        for line in f:
            digest.update(line)
            sid,h,records,missing=json.loads(line)
            key=bytes.fromhex(h)
            assert len(key)==24 and (prev is None or prev<(sid,key))
            assert records and len(missing)==len(set(missing))
            assert all(0<=g<11520 for g in missing)
            counts[sid,23]+=11520;counts[sid,21]+=11520-len(missing)
            prev=(sid,key);rows+=1
            if len(sample)<args.samples:sample.append((sid,key,records,set(missing)))
            elif args.samples:
                j=rng.randrange(rows)
                if j<args.samples:sample[j]=(sid,key,records,set(missing))
    assert digest.hexdigest()==summary['ledger_sha256']
    for row in summary['rows']:
        for budget in (21,23):assert counts[row['slice'],budget]==row[f'states{budget}']
    checks=0;missing_checks=0
    for sid,key,records,missing in sample:
        # Independent price intersection for every recorded unavailable g.
        for g in missing:
            for rec in records:
                assert reader.witness(sid,key,g,rec,21) is None
            missing_checks+=1
            assert reader.witness(sid,key,g,records[0],23) is not None
            checks+=1
        for _ in range(2):
            g=rng.randrange(11520)
            if g in missing:continue
            for budget in (21,23):
                witness=next((v for rec in records if
                    (v:=reader.witness(sid,key,g,rec,budget)) is not None),None)
                assert witness is not None
                checks+=1
    result=dict(keys=rows,sha256=digest.hexdigest(),sampled_keys=len(sample),
                dual_replays=checks,missing_price_checks=missing_checks,
                seconds=round(monotonic()-start,3),
                scope='Ledger totals and sampled physical witnesses, including sampled '
                      'price exclusions. Exhaustiveness depends on the producing search.')
    Path(str(stem)+'-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
