"""Count edge-bucket orbits in the benchmark's fixed named-palette slice."""
from collections import Counter
from itertools import permutations
from math import factorial,prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import group_actions,parity
from global_checker_guard_slice_seeds import S

# Frozen from batch-edge/body.hex. Native benchmark side 1 is Python S[0].
BODY=bytes.fromhex('23201e191c1a1b21221d181f24242425252526262627282a272b282929292a272b2a2b28')
SIDE=0

def cycles(p):
    seen=set()
    out=[]
    for i in range(len(p)):
        if i in seen:continue
        a=[];j=i
        while j not in seen:
            seen.add(j);a.append(j);j=p[j]
        out.append(a)
    return sorted(out,key=lambda a:(len(a),a[0]))

def fixed_even(p,c):
    # x = c x p iff x conjugates p to c^{-1}.
    ci=[c.index(i) for i in range(len(c))]
    a,b=cycles(p),cycles(ci)
    if [len(v) for v in a]!=[len(v) for v in b]:return 0
    counts=Counter(map(len,a))
    z=prod(k**n*factorial(n) for k,n in counts.items())
    # An even-length cycle or equal-length cycles give an odd centralizer.
    if any(k%2==0 or n>1 for k,n in counts.items()):return z//2
    witness=list(range(len(p)))
    for u,v in zip(a,b):
        for i,j in zip(u,v):witness[i]=j
    return z if parity(witness)==0 else 0

def control():
    ps=list(permutations(range(4)))
    for p in ps:
        for c in ps:
            brute=sum(parity(x)==0 and all(c[x[p[i]]]==x[i] for i in range(4))
                      for x in ps)
            assert fixed_even(p,c)==brute

def main():
    control()
    assert len(BODY)==36 and sorted(BODY[:12])==list(range(24,36))
    edge=tuple(v-24 for v in BODY[:12])
    x=bytes(24)+BODY
    sites=S[SIDE]
    palette=bytes(x[i] for i in sites)
    group=group_actions()
    h=[(n,p,c) for n,(p,c) in enumerate(group)
       if p[sites[0]] in sites and bytes(c[x[p[i]]] for i in sites)==palette]
    rows=[]
    images=set()
    for n,p,c in h:
        pe=tuple(p[i]-24 for i in range(24,36))
        ce=tuple(c[i]-24 for i in range(24,36))
        assert sorted(pe)==sorted(ce)==list(range(12)) and parity(pe)==parity(ce)
        image=tuple(ce[edge[pe[i]]] for i in range(12))
        images.add(image)
        rows.append(dict(group_index=n,fixed_even_edges=fixed_even(pe,ce),
                         edge_image=''.join(format(i,'x') for i in image)))
    assert len(h)==len(images)==1
    total=sum(r['fixed_even_edges'] for r in rows)
    assert total%len(h)==0
    return dict(side=SIDE,body=BODY.hex(),palette=palette.hex(),
        palette_stabilizer=len(h),source_edge_orbit=len(images),
        even_edge_permutations=factorial(12)//2,edge_bucket_orbits=total//len(h),
        fixed_count_histogram=dict(sorted(Counter(r['fixed_even_edges'] for r in rows).items())),
        elements=rows,
        scope='Edge buckets within this fixed named palette, under its paired-symmetry '
              'stabilizer. Assumes the legal census permits every even edge permutation. '
              'This counts bucket orbits, not solved states or completion time.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
