"""Independent replay and projection-injectivity audit of the fixed-body ledgers."""
from collections import Counter
from hashlib import sha256
import gzip,json
from time import monotonic
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import proj
from global_checker_unseamed_three_run import act
from global_checker_route import A,B,End
from extend23 import check
from model import solved,step

def main():
    start=monotonic()
    a,b=End(A),End(B)
    multiplicity=[]
    for side,(left,right) in enumerate(((a,b),(b,a))):
        sites=S[1-side]
        cores=[proj(p,sites) for p in right.core]
        assert len(set(cores))==11520
        base=bytes(solved[i] for i in sites)
        maximum=0
        for t in left.trit:
            x=act(base,proj(t,sites))
            maximum=max(maximum,max(Counter(act(x,p) for p in cores).values()))
        multiplicity.append(maximum)
    assert multiplicity==[1,1]
    corners=sorted(step(solved,p)[:24] for p in a.core)
    out={}
    for budget in (21,23):
        meta=json.loads((ROOT/f'results/global-checker-adaptive-four-run-{budget}.json').read_text())
        raw=gzip.open(ROOT/f'results/global-checker-adaptive-four-run-{budget}.tsv.gz','rb').read()
        assert sha256(raw).hexdigest()==meta['ledger_sha256']
        body=bytes.fromhex(meta['target_body'])
        rows=[line.split('\t') for line in raw.decode().splitlines()]
        assert len(rows)==len(corners)==11520
        found={}
        for ix,row in enumerate(rows):
            assert int(row[0])==ix
            if row[1]=='-':continue
            cost=int(row[1]); word=[int(c,16) for c in row[4]]
            assert len(word)==cost<=budget
            check(corners[ix]+body,word,budget)
            found[ix]=cost
        assert len(found)==meta['covered']
        out[budget]=found
    assert all(out[23].get(ix)==cost for ix,cost in out[21].items())
    return dict(projected_core_max_multiplicity=multiplicity,
                replayed={str(n):len(v) for n,v in out.items()},
                extra_at_23=len(out[23])-len(out[21]),
                seconds=round(monotonic()-start,3),
                scope='Fixed-body physical replay and finite projection checks; no global union.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
