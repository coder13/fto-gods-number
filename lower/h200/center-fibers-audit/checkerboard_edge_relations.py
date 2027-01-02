"""Enumerate short alternating relations in the two checkerboard edge groups."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,B,factor
from model import identity

def mul(p,q):
    return q.translate(p+bytes(256-len(p)))

def main():
    groups=[]
    for faces in (A,B):
        g,_=factor([m for f in faces for m in (f,f+8)],set(range(24,36)))
        groups.append([bytes(i-24 for i in p[24:36]) for p in g])
    one=bytes(range(12))
    assert all(len(g)==len(set(g))==81 and g[0]==one for g in groups)
    assert all(all(bytes(p.index(i) for i in range(12)) in g for p in g)
               for g in groups)
    nontrivial=[g[1:] for g in groups]
    assert not set(nontrivial[0])&set(nontrivial[1])
    products=[]
    for s in range(2):
        d={}
        for i,p in enumerate(groups[s][1:],1):
            for j,q in enumerate(groups[1-s][1:],1):
                r=mul(p,q)
                assert r not in d
                d[r]=(i,j)
        products.append(d)
    # A relation of length 3 is an equality between a single factor
    # and the reverse of a two-factor suffix.
    three=[len(set(groups[s][1:]) & products[s].keys()) for s in range(2)]
    assert three==[0,0]
    hits=sorted(products[0].keys() & products[1].keys())
    relations=[]
    for p in hits:
        a,b=products[0][p]
        bp,ap=products[1][p]
        assert mul(groups[0][a],groups[1][b])==mul(groups[1][bp],groups[0][ap])
        relations.append(dict(a=a,b=b,b_prime=bp,a_prime=ap,
                              direct_commutation=(a==ap and b==bp),
                              product=p.hex()))
    return dict(group_sizes=list(map(len,groups)),
                length2_common_nonidentity=0,length3_common_products=three,
                length4_distinct_shared_products=len(hits),
                length4_direct_commutations=sum(r['direct_commutation'] for r in relations),
                relations=relations,
                indexing='BFS order from factor(), using face turns in A or B order, '
                         'with both directions per face. Products use model.step order.',
                scope='Nonidentity edge trits in alternating runs. Equalities concern '
                      'the edge projection only.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
