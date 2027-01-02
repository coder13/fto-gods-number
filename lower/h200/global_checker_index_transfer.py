"""Try bounded one-turn transfers within the frozen indexed gap panel.

Only positive receipts are produced. All transported solutions are replayed
in both models. The starting inventory is the indexed hit union, not every
historical partial inventory. No absence of a transfer proves a lower bound.
"""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from global_checker_index_residual import reconcile, GAPS
from inverse_six_test import conjugate
from neighbor_seeds import simplify_neighbor
from extend23 import check
from model import corner_tree, frames, group_actions, play, require


def run(rounds):
    report, remaining, hits = reconcile(193)
    rows = [l.split() for l in GAPS.read_text().splitlines()]
    bodies = [bytes.fromhex(r[0]) for r in rows]
    lookup = {b:r for r,b in enumerate(bodies)}
    corners = sorted(corner_tree())
    ci = {c:i for i,c in enumerate(corners)}
    acts = [(p,c+bytes(196)) for p,c in group_actions()]
    # For a body move, retain *all* minimizers to canonicalize the corner.
    from functools import lru_cache
    @lru_cache(None)
    def route(r,m):
        b = play(bytes(24)+bodies[r],(m,))[24:]
        images = [bytes(c[b[j-24]] for j in p[24:]) for p,c in acts]
        low = min(images)
        dest = lookup.get(low)
        if dest is None:
            return None
        return dest,tuple(g for g,v in enumerate(images) if v==low)

    @lru_cache(None)
    def inverse_moves(g):
        mapping = conjugate(acts[g][0])
        return tuple(mapping.index(m) for m in range(16))

    known = {k:tuple(int(c,16) for c in w) for k,w in hits.items()}
    pending = set(remaining)
    added = {}
    gains = []
    for iteration in range(rounds):
        batch = {}
        for r,i in sorted(pending):
            corner = corners[i]
            for m in range(16):
                rt = route(r,m)
                if rt is None:
                    continue
                d,gs = rt
                # Corner motion depends only on the move, not the body.
                moved = play(corner+bytes(36),(m,))[:24]
                j,g = min((ci[bytes(c[moved[k]] for k in p[:24])],g)
                          for g in gs for p,c in (acts[g],))
                w = known.get((d,j))
                if w is None:
                    continue
                back = inverse_moves(g)
                w0 = tuple(back[x] for x in w)
                v = simplify_neighbor(m^8,w0,True)
                if v is None:
                    continue
                v = tuple(v)
                s = corner+bodies[r]
                require(len(v)<=23 and play(s,v) in frames, 'transfer replay')
                check(s,v)
                batch[r,i] = (v,(d,j,m,g))
                break
        for k,(v,_) in batch.items():
            known[k] = v
        added.update(batch)
        pending.difference_update(batch)
        gains.append(len(batch))
        if not batch:
            break
    closed_before = set(report['complete_rows'])
    open_after = {r for r,i in pending}
    newly_closed = sorted(set(range(len(rows)))-open_after-closed_before)
    return added,dict(round_gains=gains,added=len(added),
        remaining=len(pending),newly_closed_rows=newly_closed,
        scope='Indexed gap panel through wave 193 only; one-turn transfers from '
              'indexed hits, using same-face and commuting cancellation. '
              'Every new solution dual-replayed; no global novelty or exclusion claim.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rounds',type=int,default=3)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    require(1<=a.rounds<=10,'round cap')
    added,report=run(a.rounds)
    a.output.mkdir(exist_ok=False,parents=True)
    raw=''.join(f'{r}\t{i}\t'+''.join(format(m,'x') for m in w)+
        '\t'+'\t'.join(map(str,src))+'\n'
        for (r,i),(w,src) in sorted(added.items())).encode()
    (a.output/'transfers.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    report['transfers_sha256']=sha256(raw).hexdigest()
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
