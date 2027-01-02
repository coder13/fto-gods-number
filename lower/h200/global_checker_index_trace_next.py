"""Extended-prefix two-turn splices between indexed targets, with exact transport.

The source bank consists of the frozen indexed hits and their one-turn
transfers. Candidates reduce same-face turns across any commuting suffix. This
is a positive-only bounded closure, not an exhaustive solution search.
"""
import argparse
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from global_checker_index_residual import reconcile, GAPS, ROOT
from inverse_six_test import conjugate
from extend23 import check
from model import corner_tree, frames, group_actions, play, require

sys.path.insert(0,str(ROOT/'upper/construct23'))
from neighbor_seeds import COMMUTES

def reduce_prefix(w):
    stack=[]
    for m in w:
        j=len(stack)-1
        while j>=0 and stack[j]%8!=m%8 and COMMUTES[stack[j]][m]:
            j-=1
        if j>=0 and stack[j]%8==m%8:
            if stack[j]==m: stack[j]=m^8
            else: del stack[j]
        else: stack.append(m)
    return tuple(stack)

@lru_cache(maxsize=20000)
def candidates(prefix,length):
    out=[]
    for a in range(16):
        for b in range(16):
            v=reduce_prefix((a,b)+prefix)
            if len(v)+length-len(prefix)<=23:
                out.append((a,b,v))
    return out


def run(transfer, previous):
    _, pending, hits = reconcile(193)
    rows = [l.split() for l in GAPS.read_text().splitlines()]
    bodies = [bytes.fromhex(r[0]) for r in rows]
    corners = sorted(corner_tree())
    ci = {c:i for i,c in enumerate(corners)}
    acts = list(group_actions())
    act_index = {a:i for i,a in enumerate(acts)}
    inverse = []
    for p,c in acts:
        ip = bytes(p.index(j) for j in range(60))
        ic = bytes(c.index(j) for j in range(60))
        inverse.append(act_index[ip,ic])
    full = [(p,c+bytes(196)) for p,c in acts]
    # Map every oriented body back to all canonicalizing actions.
    images = {}
    for r,b in enumerate(bodies):
        for g,(p,c) in enumerate(full):
            image=bytes(c[b[j-24]] for j in p[24:])
            images.setdefault(image,[]).append((r,inverse[g]))
    @lru_cache(None)
    def route(r,a,b):
        moved = play(bytes(24)+bodies[r],(b^8,a^8))[24:]
        return images.get(moved,())
    @lru_cache(None)
    def rename(g):
        return conjugate(acts[g][0])

    known = {k:tuple(int(c,16) for c in w) for k,w in hits.items()}
    pending = set(pending)
    for folder in (transfer,previous):
        raw = gzip.decompress((folder/'transfers.tsv.gz').read_bytes())
        meta = json.loads((folder/'report.json').read_text())
        require(sha256(raw).hexdigest()==meta['transfers_sha256'],'transfer digest')
        for l in raw.decode().splitlines():
            r,i,w,*_ = l.split()
            key=int(r),int(i)
            v=tuple(int(c,16) for c in w)
            require(key in pending and len(v)<=23 and
                    play(corners[key[1]]+bodies[key[0]],v) in frames,'transfer witness')
            known[key]=v
            pending.remove(key)
    added={}
    for (r,i),w in sorted(known.items()):
        if len(w)<2:
            continue
        for a,b,v in candidates(w,len(w)):
            routes=route(r,a,b)
            if not routes:
                continue
            moved=play(corners[i]+bodies[r],(b^8,a^8))
            for d,g in routes:
                p,c=full[g]
                dest=ci[bytes(c[moved[j]] for j in p[:24])]
                key=d,dest
                if key not in pending or key in added:
                    continue
                sol=tuple(rename(g)[m] for m in v)
                s=corners[dest]+bodies[d]
                require(len(sol)<=23 and play(s,sol) in frames,'splice replay')
                check(s,sol)
                added[key]=(sol,(r,i,a,b,g))
    closed_before={r for r,i in pending}
    closed_after={r for r,i in pending-added.keys()}
    return added,dict(added=len(added),remaining=len(pending)-len(added),
        newly_closed_rows=sorted(closed_before-closed_after),
        scope='Two-turn commuting traces from indexed hits and previously checked transfers. '
              'Every addition dual-replayed; no negative or global novelty claim.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('transfer',type=Path)
    p.add_argument('previous',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    added,report=run(a.transfer,a.previous)
    a.output.mkdir(exist_ok=False,parents=True)
    raw=''.join(f'{r}\t{i}\t'+''.join(format(m,'x') for m in w)+'\t'+
                '\t'.join(map(str,src))+'\n'
                for (r,i),(w,src) in sorted(added.items())).encode()
    (a.output/'transfers.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    report['transfers_sha256']=sha256(raw).hexdigest()
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
