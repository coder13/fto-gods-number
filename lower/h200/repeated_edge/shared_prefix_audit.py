"""Reconstruct shared-prefix certificates from their frozen source rows."""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import time

from cross_body_splice import family, ledger, inverse
from dual_replay import DualVerifier
from inverse_six_test import conjugate
from model import frames, group_actions, play, step, undo


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('donors',type=Path,nargs='+')
    p.add_argument('--remaining',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    start=time.perf_counter()
    r=json.loads(a.report.read_text());e=a.report.with_suffix('.tsv.gz')
    ds=[dict(words=sha(d/'words.tsv'),selection=sha(d/'selection.json')) for d in a.donors]
    if (sha(a.target)!=r['target_sha256'] or sha(e)!=r['evidence_sha256']
        or ds!=r['donor_sha256'] or (sha(a.remaining) if a.remaining else None)!=r['remaining_sha256']):
        raise ValueError('input digest')
    target=ledger(a.target);sources=[target]+[family(d) for d in a.donors]
    known={x for x,_ in target};body=target[0][0][24:]
    remaining={bytes.fromhex(l.split()[1]) for l in a.remaining.read_text().splitlines()} if a.remaining else set()
    acts=group_actions();invs=[(inverse(p),inverse(c)) for p,c in acts]
    def apply(x,pair):
        p,c=pair
        return step(c,step(x,p))
    @lru_cache(maxsize=None)
    def turns(i):
        f=conjugate(acts[i][0])
        return f,inverse(bytes(f))
    seen=set();hits=[];counts=Counter()
    with gzip.open(e,'rt') as f, DualVerifier(3,reverse_physical=True) as dual:
        for line in f:
            raw,w,si,ri,k,di,dr,dk,g,dg=line.split()
            x=bytes.fromhex(raw);w=tuple(int(m,16) for m in w)
            si,ri,k,di,dr,dk,g,dg=map(int,(si,ri,k,di,dr,dk,g,dg))
            _,sw=sources[si][ri];dx,dw=sources[di][dr]
            if not (0<=k<=len(sw) and 0<=dk<=len(dw)):raise ValueError('cut')
            u=sw[:k];dy=play(dx,dw[:dk]);z=apply(dy,acts[dg])
            if z[24:]!=apply(play(bytes(24)+body,u),acts[g])[24:]:
                raise ValueError('body alignment')
            expected=play(apply(z,invs[g]),undo(u))
            answer=u+tuple(turns(g)[1][turns(dg)[0][m]] for m in dw[dk:])
            if (x!=expected or w!=answer or x[24:]!=body or x in known or x in seen
                or len(w)>23 or play(x,w) not in frames):
                raise ValueError('reconstruction')
            seen.add(x);dual.add(x,w);counts[di]+=1
            if x in remaining:hits.append(dict(state=x.hex(),solution=''.join(format(m,'x') for m in w)))
        dual.verify()
    if len(seen)!=r['novel'] or sorted(h['state'] for h in hits)!=r['remaining_hits']:
        raise ValueError('count')
    result=dict(scope='Raw positive certificates relative to frozen target and remaining snapshots; no global credit.',
                report_sha256=sha(a.report),evidence_sha256=sha(e),target_sha256=sha(a.target),
                donors=ds,remaining_sha256=r['remaining_sha256'],verified=len(seen),
                suffix_donor_counts=dict(counts),remaining_hits=hits,seconds=time.perf_counter()-start)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
