"""Check all new frame recipes and price-improvement provenance independently."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from extend23 import check
from global_checker_adaptive_stripe import action
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from model import frames, identity, play, solved, step, undo

D = Path(__file__).resolve().parent / 'results'


def read_checked(name, digest):
    with gzip.open(D/name, 'rb') as f:
        raw = f.read()
    assert hashlib.sha256(raw).hexdigest() == digest
    return [tuple(map(int, row.split())) for row in raw.splitlines()]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--word',nargs=3,type=int,metavar=('Q','G','BUDGET'))
    args=ap.parse_args()
    report = json.loads((D/'global-checker-six-frames.json').read_text())
    original = json.loads((D/(report['source']+'.json')).read_text())
    diag = report['diagonal']
    base = json.loads((D/'global-checker-six-diagonal.json').read_text())
    old = {q:(u,v) for q,u,v in read_checked(base['counts_file'],base['counts_sha256'])}
    counts = {q:(u,v) for q,u,v in read_checked(diag['counts_file'],diag['counts_sha256'])}
    assert all(0<=u<=v<=11520 for u,v in counts.values())
    assert all(q in counts and counts[q][0]>=u and counts[q][1]>=v for q,(u,v) in old.items())
    assert [sum(v[i] for v in counts.values()) for i in range(2)] == [
        diag['states']['21'],diag['states']['23']]
    a,b = End(A),End(B); ends=(a,b)
    colors = [sorted({solved[h] for h in sites}) for sites in S]
    enc = lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    bp = [inv(proj(p,S[1])) for p in b.core]
    visible = {step(solved[:24],p[:24]):i for i,p in enumerate(b.core)}
    rows = read_checked(diag['recipes_file'],diag['recipes_sha256'])
    if args.word:
        q,g,budget=args.word
        assert 0<=q<1<<24 and 0<=g<11520 and budget in (21,23)
        bc=[p[:24] for p in b.core]; bi={p:i for i,p in enumerate(bc)}
        for k,P,n,cost,fi,ti,*cs in rows:
            if k!=q: continue
            last=bi[mul(inv(bc[P]),bc[g])]
            price=cost+b.depth[81*last+n]
            if price>budget: continue
            ts=report['reports'][fi-1]['selected_tuples'][ti]
            word=[]
            for j,(c,t) in enumerate(zip(cs,ts)):
                word+=ends[j%2].path(81*c+t)
            word+=b.path(81*last+n)
            x=play(frames[fi],word)
            assert len(word)==price and visible[x[:24]]==g
            assert sum(v<<(2*i) for i,v in enumerate(action(enc(x,1),bp[g])))==q
            goal=check(x,undo(word),budget)
            print(json.dumps(dict(state=x.hex(),solution=''.join(format(m,'x') for m in undo(word)),
                                  price=price,goal_frame=frames.index(goal)),indent=2))
            return
        print('No added recipe covers this coordinate; check the frame-zero atlas separately.')
        return
    seen = set()
    for q,P,n,cost,fi,ti,*cs in rows:
        assert len(cs)==5 and (q,P,n) not in seen
        seen.add((q,P,n))
        ts = report['reports'][fi-1]['selected_tuples'][ti]
        assert n==ts[5]
        p=identity; d=0
        for j,(c,t) in enumerate(zip(cs,ts)):
            end=ends[j%2]
            p=mul(mul(p,end.core[c]),end.trit[t]); d+=end.depth[81*c+t]
        x=step(frames[fi],mul(p,b.trit[n]))
        assert d==cost and x[24:36].hex()==original['edge']
        assert enc(x,0).hex()==original['fixed_palette'] and visible[x[:24]]==P
        k=sum(v<<(2*i) for i,v in enumerate(action(enc(x,1),bp[P])))
        assert q==k
    print(json.dumps(dict(recipe_rows=len(rows),count_rows=len(counts),
        old_count_rows=len(old),monotone=True,states=diag['states'],
        scope='Full labelled recipe provenance and count-file integrity; native, not Lean.'),indent=2))


if __name__=='__main__':main()
