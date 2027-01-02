"""Independent shallow enumeration of the reverse palette DP (depth <=3)."""
from collections import Counter
import json
from pathlib import Path
from global_checker_guard_slice_seeds import S,inv
from model import allow,group_actions,moves,solved,step

D=Path(__file__).resolve().parent/'results'

def main():
    plan=json.loads((D/'global-checker-guard-selected-slices.json').read_text())
    reps=[bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    targets=[set(),set()]
    for p,c in group_actions():
        t=next(t for t in range(2) if {p[i] for i in S[0]}==set(S[t]))
        ci=inv(c);d={p[i]:ci[v] for i,v in zip(S[0],reps[12])}
        targets[t].add(bytes(d[i] for i in S[t]))
    ok=lambda a,b: a%8!=b%8 and (a%8<b%8 or step(moves[a],moves[b])!=step(moves[b],moves[a]))
    assert all(ok(a,b)==bool(allow[16*a+b]) for a in range(16) for b in range(16))
    meta=json.loads((D/'global-checker-shared-six-8x32.json').read_text())
    colors=sorted({solved[i] for i in S[0]})
    source=bytes(colors[v] for v in bytes.fromhex(meta['fixed_palette']))
    perms=[[bytes(S[t].index(m[i]) for i in S[t]) for m in moves] for t in range(2)]
    iperms=[[bytes(p.index(i) for i in range(len(p))) for p in row] for row in perms]
    rows=json.loads((D/'global-checker-right-atlas-projection.json').read_text())['reports'][0]['rows']
    for k in range(4):
        n=[0]
        def forward(x,word):
            if len(word)==k:
                n[0]+=x in targets[0];return
            for m in range(16):
                if not word or ok(word[-1],m):
                    forward(bytes(x[i] for i in perms[0][m]),word+(m,))
        forward(source,())
        maxima=[]
        for side in range(2):
            counts=Counter()
            def backward(x,word):
                if len(word)==k:counts[x]+=1;return
                for m in range(16):
                    if not word or ok(m,word[0]):
                        backward(bytes(x[i] for i in iperms[side][m]),(m,)+word)
            for target in targets[side]:backward(target,())
            maxima.append(max(counts.values()))
        assert (n[0],*maxima)==(rows[k]['preserving_words'],
            rows[k]['preserving_words_max'],rows[k]['swapping_words_max'])
    print('Independent palette enumeration agrees through depth 3 for both sides.')
if __name__=='__main__':main()
