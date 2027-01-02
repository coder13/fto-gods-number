"""Independently reconstruct and dual-replay exported cross-body splices."""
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
    report=json.loads(a.report.read_text())
    evidence=a.report.with_suffix('.tsv.gz')
    if (sha(a.target)!=report['target_sha256'] or sha(evidence)!=report['evidence_sha256']
        or [sha(d/'words.tsv') for d in a.donors]!=report['donor_sha256']):
        raise ValueError('input digest')
    targets=ledger(a.target)
    donors=[family(d) for d in a.donors]
    acts=group_actions()
    invs=[(inverse(p),inverse(c)) for p,c in acts]
    @lru_cache(maxsize=None)
    def turns(i):
        f=conjugate(acts[i][0])
        return f,inverse(bytes(f))
    def apply(x,pair):
        p,c=pair
        return step(c,step(x,p))
    remaining=None
    if a.remaining:
        remaining={bytes.fromhex(l.split()[1]) for l in a.remaining.read_text().splitlines()}
        if any(len(x)!=60 or x[24:]!=targets[0][0][24:] for x in remaining):
            raise ValueError('remaining body mismatch')
    known={x for x,_ in targets};seen=set();hits=[];donor_counts=Counter()
    with gzip.open(evidence,'rt') as f, DualVerifier(3,reverse_physical=True) as dual:
        for line in f:
            raw,w,ti,k,di,index,dk,g,dg=line.split()
            x=bytes.fromhex(raw);w=tuple(int(m,16) for m in w)
            ti,k,di,index,dk,g,dg=map(int,(ti,k,di,index,dk,g,dg))
            tx,tw=targets[ti];dx,dw=donors[di][index]
            if k>len(tw) or dk>len(dw):raise ValueError('cut')
            ty=play(tx,tw[:k]);dy=play(dx,dw[:dk])
            z=apply(dy,acts[dg])
            if z[24:]!=apply(ty,acts[g])[24:]:raise ValueError('meeting alignment')
            mapped=apply(z,invs[g])
            expected=play(mapped,undo(tw[:k]))
            answer=tw[:k]+tuple(turns(g)[1][turns(dg)[0][m]] for m in dw[dk:])
            if (expected!=x or answer!=w or x in known or x in seen or len(w)>23
                or play(x,w) not in frames):raise ValueError('reconstruction')
            seen.add(x);dual.add(x,w);donor_counts[di]+=1
            if remaining is not None and x in remaining:hits.append(dict(state=x.hex(),solution=''.join(format(m,'x') for m in w)))
        dual.verify()
    if len(seen)!=report['novel']:raise ValueError('count')
    result=dict(scope='Reconstructed and dual-replayed cross-body positives only. '
                      'Remaining-set comparison is a raw-state snapshot, not global coverage.',
                report_sha256=sha(a.report),evidence_sha256=sha(evidence),
                target_sha256=sha(a.target),
                donor_selection_sha256=[sha(d/'selection.json') for d in a.donors],
                donor_words_sha256=[sha(d/'words.tsv') for d in a.donors],
                verified=len(seen),donor_counts=dict(donor_counts),
                remaining_sha256=sha(a.remaining) if a.remaining else None,
                remaining_hits=hits if remaining is not None else None,
                seconds=time.perf_counter()-start)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
