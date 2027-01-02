"""Independent direct-core audit of the bounded trit-transfer pilot."""
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from global_checker_adaptive_stripe import action
from global_checker_guard_slice_seeds import S, transform
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from model import frames, group_actions, identity, moves, solved, step

D=Path(__file__).resolve().parent/'results'


def read(name, digest):
    raw=gzip.decompress((D/name).read_bytes())
    assert hashlib.sha256(raw).hexdigest()==digest
    return [l.split() for l in raw.splitlines()]


def main():
    report=json.loads((D/'global-checker-six-trit-transfer.json').read_text())
    fr=json.loads((D/'global-checker-six-frames.json').read_text())
    plan=json.loads((D/'global-checker-guard-selected-slices.json').read_text())
    named=[bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    group=[(p,c) for p,c in group_actions() if {p[i] for i in S[0]}==set(S[0])]
    a,b=End(A),End(B); ends=(a,b)
    colors=[sorted({solved[h] for h in s}) for s in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    bc=[p[:24] for p in b.core]; bi={p:i for i,p in enumerate(bc)}
    visible={step(solved[:24],p):i for i,p in enumerate(bc)}
    bp=[inv(proj(p,S[1])) for p in b.core]
    rows=read(report['recipes_file'],report['recipes_sha256'])
    counts=read(report['counts_file'],report['counts_sha256'])
    masks=defaultdict(lambda:[set(),set()]); checked_posts=set()
    for row in rows:
        sid=int(row[0]); edge=bytes.fromhex(row[1].decode())
        q,P,n,cost,orig,post,fi,ti,*cs=map(int,row[2:])
        p,c=(inv(t) for t in group[post])
        if post not in checked_posts:
            bm={moves[m] for m in b.moves}
            assert {mul(inv(p),mul(m,p)) for m in bm}==bm
            checked_posts.add(post)
        ts=fr['reports'][fi-1]['selected_tuples'][ti]
        assert 0<=orig<81 and len(cs)==5
        assert mul(inv(p),mul(b.trit[orig],p))==b.trit[n]
        perm=identity; d=0
        for j,(core,trit) in enumerate(zip(cs,ts)):
            end=ends[j%2]
            perm=mul(mul(perm,end.core[core]),end.trit[trit]);d+=end.depth[81*core+trit]
        x=transform(step(frames[fi],mul(perm,b.trit[orig])),p,c)
        assert d==cost and x[24:36]==edge and bytes(x[i] for i in S[0])==named[sid]
        assert visible[x[:24]]==P
        assert sum(v<<(2*i) for i,v in enumerate(action(enc(x,1),bp[P])))==q
        for last in range(11520):
            price=cost+b.depth[81*last+n]
            if price>23:continue
            g=bi[mul(bc[P],bc[last])]
            masks[sid,edge,q][1].add(g)
            if price<=21:masks[sid,edge,q][0].add(g)
    for row in counts:
        sid=int(row[0]);edge=bytes.fromhex(row[1].decode());q,c21,c23=map(int,row[2:])
        assert tuple(map(len,masks[sid,edge,q]))==(c21,c23)
    assert len(masks)==len(counts)
    print(json.dumps(dict(recipes=len(rows),buckets=len(counts),posts=len(checked_posts),
        states=[sum(len(m[i]) for m in masks.values()) for i in (0,1)],
        scope='Independent direct-core union and full-site recipe provenance.'),indent=2))


if __name__=='__main__':main()
