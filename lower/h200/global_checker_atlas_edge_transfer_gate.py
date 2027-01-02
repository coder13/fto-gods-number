"""Exact short edge-only transfer gate for the frozen fixed-edge atlas.

All paired actions are allowed. Edge distance is a necessary condition for
transporting an atlas receipt by an appended word. No full-state claim.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import json

from inverse_six_test import conjugate
from model import group_actions, moves, step, undo

ROOT = Path(__file__).resolve().parent
SOURCE = bytes.fromhex('201b18231c1d1e1f1a212219')


def apply(edge, p):
    return bytes(edge[p[i]-24] for i in range(24,36))


def ball(start, depth):
    paths = {start: ()}
    layer = {start: ()}
    for _ in range(depth):
        nxt = {}
        for x, word in layer.items():
            for m, p in enumerate(moves):
                y = apply(x,p)
                if y not in paths and y not in nxt:
                    nxt[y] = word+(m,)
        paths.update(nxt)
        layer = nxt
    return paths


def main():
    start=perf_counter()
    gate=ROOT/'results/global-checker-stripe-residual-gate.json'
    targets={r['label']:bytes.fromhex(r['edge'])
             for r in json.loads(gate.read_text())['rows']}
    small=ball(SOURCE,3)
    group=group_actions()
    orbit={}
    for gid,(p,c) in enumerate(group):
        ren=conjugate(p)
        assert all(step(moves[m],p)==step(p,moves[ren[m]]) for m in range(16))
        for x,w in small.items():
            y=bytes(c[x[p[i]-24]] for i in range(24,36))
            candidate=(len(w),gid,tuple(ren[m] for m in w))
            if y not in orbit or candidate<orbit[y]:
                orbit[y]=candidate
    rows=[]
    for label,target in targets.items():
        back=ball(target,4)
        matches=[(d+len(v),gid,w,v) for x,v in back.items()
                 if x in orbit for d,gid,w in [orbit[x]]]
        if matches:
            d,gid,w,v=min(matches)
            p,c=group[gid]
            x=bytes(c[SOURCE[p[i]-24]] for i in range(24,36))
            path=w+tuple(undo(v))
            for m in path:x=apply(x,moves[m])
            assert x==target and len(path)==d
            witness=''.join(format(m,'x') for m in path)
        else:
            d=None;gid=None;witness=None
        rows.append(dict(label=label,edge_distance_up_to_7=d,
                         required_source_price_at_most=None if d is None else 23-d,
                         symmetry=gid,edge_only_word=witness,
                         backward_states=len(back)))
    # Independent direct radius-two check for all targets.
    source_edges={bytes(c[SOURCE[p[i]-24]] for i in range(24,36))
                  for p,c in group}
    for row in rows:
        hit=bool(source_edges & set(ball(targets[row['label']],2)))
        assert hit==(row['edge_distance_up_to_7'] is not None
                     and row['edge_distance_up_to_7']<=2)
    result=dict(source_edge=SOURCE.hex(),source_orbit=len(source_edges),
        source_radius=3,source_ball=len(small),source_orbit_radius3=len(orbit),
        backward_radius=4,maximum_exact_distance=7,rows=rows,
        input_sha256=sha256(gate.read_bytes()).hexdigest(),
        seconds=round(perf_counter()-start,3),
        scope='Exact edge-only distance from the atlas edge under all 576 paired '
              'actions, through radius seven. Completeness uses a 3+4 split '
              'and generator conjugation. An edge match need not match either '
              'center palette or corners. A source receipt of price d and an '
              'appended path of length r require d+r<=23. No full-state coverage '
              'or novelty is inferred.')
    out=ROOT/'results/global-checker-atlas-edge-transfer-gate.json'
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('source_orbit','source_ball',
            'source_orbit_radius3','rows','seconds')},indent=2))

if __name__=='__main__':main()
