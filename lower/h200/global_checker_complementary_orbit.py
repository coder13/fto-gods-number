"""Lift the pinned complementary pair by all B-preserving paired actions.

This counts distinct B blocks, not global novelty or A/B union. Each key is
a complete right B orbit in the 60-site model, including all trits.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT, transform
from global_checker_interleaved_fiber import inv, mul
from global_checker_route import B, End
from family_wave_dual import check
from model import group_actions, identity, moves, solved, step


def main():
    start=monotonic()
    path=ROOT/'results/global-checker-complementary-stripe.json'
    data=json.loads(path.read_text())
    report=json.loads((ROOT/'results/global-checker-mixed-offsets.json').read_text())
    r,=[r for r in report['reports'] if (r['left'],r['right'])==(10,10)]
    bad={__import__('model').play(identity,[int(c,16) for c in row['scramble']])
         for row in r['offsets']}
    b=End(B)
    ci={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    cinv=[inv(p) for p in b.core]
    trit_edges={p[24:36]:i for i,p in enumerate(b.trit)}
    assert len(ci)==11520 and len(trit_edges)==81
    def key(z):
        v=step(z,cinv[ci[z[:24]]])
        # Unique trit normalizes the edge permutation. Minimize edge sites.
        t=min(b.trit,key=lambda p:step(v,p)[24:36])
        return step(v,t)
    x,y=data['entries']
    x,y=[bytes.fromhex(v['state']) for v in (x,y)]
    sx,sy=[[int(c,16) for c in v['solution']] for v in data['entries']]
    h=bytes.fromhex(data['relative_action'])
    assert step(x,h)==y and h not in bad and h!=identity
    check(x,sx,13);check(y,sy,13)
    group=group_actions()
    keys={}
    side_counts=Counter()
    for gi,(p,c) in enumerate(group):
        pi=inv(p)
        ren=[moves.index(mul(pi,mul(m,p))) for m in moves]
        image={ren[f]%8 for f in B}
        side='preserve' if image==set(B) else 'swap'
        assert side=='preserve' or image==set(range(8))-set(B)
        side_counts[side]+=1
        if side!='preserve':continue
        hh=mul(pi,mul(h,p))
        assert hh!=identity and hh[24:36]==identity[24:36] and hh not in bad
        xx,yy=transform(x,p,c),transform(y,p,c)
        assert step(xx,hh)==yy
        check(xx,[ren[m] for m in sx],13)
        check(yy,[ren[m] for m in sy],13)
        k=key(xx)
        assert k==key(yy)
        keys.setdefault(k,[]).append(gi)
    assert side_counts=={'preserve':288,'swap':288}
    return dict(input_sha256=sha256(path.read_bytes()).hexdigest(),
                group_actions=len(group),side_counts=side_counts,
                distinct_B_blocks=len(keys),states_per_block=933120,
                distinct_fixed_frame_states=len(keys)*933120,
                holes_in_selected_blocks=0,
                key_sha256=sorted(sha256(k).hexdigest() for k in keys),
                multiplicities=sorted(Counter(map(len,keys.values())).items()),
                replayed_transported_entries=576,
                seconds=round(monotonic()-start,3),
                scope='Exact union of B-preserving symmetry images of the pinned pair; '
                      'fixed frame. No comparison with other catalogues or full-slice claim.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
