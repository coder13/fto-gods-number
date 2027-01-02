"""Reconcile the chosen short anchor families with the frozen witness bank."""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_interleaved_fiber import act,inv,mul,proj
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from model import frames,play,step


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('survey',type=Path)
    ap.add_argument('--baseline',action='store_true',help='Read the original interleaved census as a control')
    args=ap.parse_args()
    start=time.monotonic()
    root=HERE.parent
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in json.loads((root/'results/global-checker-guard-selected-slices.json').read_text())['rows']
          for o in r['color_orbits']]
    data=json.loads(args.survey.read_text())
    survey=data['slices']
    assert len(reps)==len(survey)==24 and all(s==0 for s,t in reps)
    left,right=End(A),End(B)
    sites=S[0];edges=tuple(range(24,36))
    ta={proj(p,edges) for p in left.trit};tb={proj(p,edges) for p in right.trit}
    middles=[];cosets=set()
    for b in right.moves:
        for a in left.moves:
            u=play(bytes(range(60)),(b,a));ue=proj(u,edges)
            coset=frozenset(mul(mul(p,ue),q) for p in ta for q in tb)
            if coset in cosets:continue
            assert not any(coset & old for old in cosets)
            cosets.add(coset);middles.append(u)
    edge_index={}
    for wi,u in enumerate(middles):
        for ia,p in enumerate(left.trit):
            for ib,q in enumerate(right.trit):
                e=mul(mul(proj(p,edges),proj(u,edges)),proj(q,edges))
                assert e not in edge_index
                edge_index[e]=(wi,ia,ib)
    assert len(middles)==49
    right_corner={p[:24]:i for i,p in enumerate(right.core)}
    assert len(right_corner)==11520
    with gzip.open(root/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        bank={bytes.fromhex(line.split()[1]) for line in f}
    by_target={t:i for i,(_,t) in enumerate(reps)}
    overlap=Counter(); eligible=Counter()
    for row in survey:
        rid=row['slice'];_,target=reps[rid]
        if args.baseline:
            x=bytes.fromhex(data['anchor']['state'])
            w=[int(c,16) for c in data['anchor']['solving_scramble']]
        else:
            w=[int(c,16) for c in row['anchor_word']]
            x=play(frames[row['anchor_frame']],w)
        initial=bytes(x[i] for i in sites)
        core_index={act(initial,proj(p,sites)):i for i,p in enumerate(left.core)}
        corner_index={act(x[:24],p[:24]):p[:24] for p in right.core}
        assert len(core_index)==len(corner_index)==11520
        ei={c:i for i,c in enumerate(x[24:36])}
        assert len(ei)==12
        for y in bank:
            if bytes(y[i] for i in sites)!=target:continue
            eligible[rid]+=1
            e=bytes(ei[c] for c in y[24:36])
            hit=edge_index.get(e)
            if hit is None:continue
            wi,ia,ib=hit;u=middles[wi]
            want=act(act(bytes(y[i] for i in sites),inv(proj(right.trit[ib],sites))),
                     inv(proj(u,sites)))
            ca=core_index.get(want);relative=corner_index.get(y[:24])
            if ca is None or relative is None:continue
            cu=mul(left.core[ca][:24],u[:24])
            cb=right_corner.get(mul(inv(cu),relative))
            if cb is None or len(w)+2+left.depth[81*ca+ia]+right.depth[81*cb+ib]>21:continue
            p=mul(mul(mul(mul(left.core[ca],left.trit[ia]),u),right.core[cb]),right.trit[ib])
            if step(x,p)==y:overlap[rid]+=1
    print(json.dumps(dict(bank_states=len(bank),eligible=sum(eligible.values()),
        overlap=sum(overlap.values()),slices=[dict(slice=i,overlap=overlap[i],
            new_vs_frozen=r['states']-overlap[i]) for r in survey for i in [r['slice']]],
        seconds=round(time.monotonic()-start,3),
        scope='Each selected slice uses its own winning anchor. Only the frozen bank '
              'is reconciled. Other inventories and other anchors may overlap.'),indent=2))


if __name__=='__main__':main()
