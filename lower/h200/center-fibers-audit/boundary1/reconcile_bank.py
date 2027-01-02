"""Reconcile the new ≤21 bank against named guard and overnight panel ledgers."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import argparse,gzip,json,sys
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
sys.path.insert(0,str(H200))
from global_checker_route import A,End
from model import solved,step,play,frames

def main(panel,followup):
    candidates={}
    for name in ('subsequence-witnesses.tsv.gz','subsequence-extended-witnesses.tsv.gz'):
        with gzip.open(HERE/name,'rt') as f:
            for line in f:
                rid,x,w=line.split();key=int(rid),bytes.fromhex(x)
                candidates[key]=min(candidates.get(key,99),len(w))
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    manifest=json.loads((HERE.parent/'four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    old={}
    def match(rid,x,w):
        k=rid,x
        if k not in candidates:return
        assert play(x,[int(c,16) for c in w]) in frames
        old[k]=min(old.get(k,99),len(w))
    with gzip.open(H200/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for l in f:
            rid,x,w=l.split();match(int(rid),bytes.fromhex(x),w)
    for path,compressed in ((panel,True),(followup,False)):
        with (gzip.open(path,'rt') if compressed else path.open()) as f:
            for line in f:
                body,ix,w=line.split()
                s,n=map(int,body.split('/'))
                match(s,corners[int(ix)]+bodies[s,n],w)
    counts=Counter()
    for k,c in candidates.items():
        for cap in (21,22,23):
            if c>cap:continue
            if old.get(k,99)>cap:counts[f'new_le{cap}']+=1
            elif c<old[k]:counts[f'shorter_le{cap}']+=1
    return dict(candidate_states=len(candidates),overlap_any_cost=len(old),counts=dict(counts),
        inputs={str(p.name):sha256(p.read_bytes()).hexdigest() for p in (panel,followup)},
        scope='Named guard-slice bank, overnight panel and its pullback improvements only. '
              'No global novelty claim. Every matching baseline word is native-replayed.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--panel',type=Path,required=True)
    p.add_argument('--followup',type=Path,required=True)
    a=p.parse_args();print(json.dumps(main(a.panel,a.followup),indent=2))
