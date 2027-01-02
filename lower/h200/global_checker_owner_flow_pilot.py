"""Check the capacity cut on a physical fixed-sector incidence control."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import tarfile

from family_wave_mixed_incidence_verify import AS,BS
from global_checker_owner_flow import bound,self_test
from model import solved,require

ROOT=Path(__file__).resolve().parent
ARCHIVE=ROOT/'results/global-checker-stripe-audit-v1/packed-input.tar.gz'

def mul(a,b):return bytes(a[i] for i in b)
def inv(a):return bytes(a.index(i) for i in range(len(a)))

def run():
    with tarfile.open(ARCHIVE) as t:
        cores=[]
        for k in range(2):
            raw=t.extractfile('core'+str(k)).read()
            cores.append([raw[i:i+60] for i in range(0,len(raw),60)])
    require(all(len(c)==11520 for c in cores),'core size')
    back={mul(solved,p)[:24]:inv(p) for p in cores[1]}
    require(len(back)==11520,'corner transversal')
    ai={v:i for i,v in enumerate(AS)};bi={v:i for i,v in enumerate(BS)}
    transforms=[]
    for p in cores[0]:
        q=mul(p,back[mul(solved,p)[:24]])
        require(q[:36]==bytes(range(36)) and all(q[i] in ai for i in AS)
                and all(q[i] in bi for i in BS),'normalized transport')
        transforms.append((bytes(ai[q[i]] for i in AS),bytes(bi[q[i]] for i in BS)))
    # Both projections are group actions on a balanced palette row.
    ap=[bytes(AS.index(p[i]) for i in AS) for p in cores[1]]
    bp=[bytes(BS.index(p[i]) for i in BS) for p in cores[0]]
    report=json.loads((ROOT/'results/global-checker-stripe-audit-v1/full/report.json').read_text())
    sample=next(v for v in report['stripe']['dense'] if v['name']=='dense-640-supplied')
    u=bytes.fromhex(sample['stripe_row'])
    image=lambda x,p:bytes(x[i] for i in p)
    require(len({image(u,p) for p in ap})==640,'A orbit')
    rng=Random(230032);v=list(bytes(solved[i] for i in BS))
    for attempt in range(10000):
        rng.shuffle(v);w=bytes(v)
        if len({image(w,p) for p in bp})==640:break
    else:raise AssertionError('no B orbit')
    # One A owner (u,w), all 11,520 corners. Map to B owners.
    neighbors=Counter((image(u,a),image(w,b)) for a,b in transforms)
    require(sum(neighbors.values())==11520 and max(neighbors.values())<=18,'incidence')
    other,overlap_n=max(neighbors.items(),key=lambda x:(x[1],x[0]))
    # Capacities are planted for the test, not observed solution certificates.
    m=640**2;g=11520
    holes,cut=bound(m,g,{'A':g},{'B':g},{('A','B'):overlap_n})
    require(holes==m*g-2*g+overlap_n,'planted two-owner overlap')
    # Independent explicit enumeration on the one A owner validates n.
    require(sum((image(u,a),image(w,b))==other for a,b in transforms)==overlap_n,'overlap')
    # Several physical owners, with unequal planted capacities. Verify the
    # sparse cut against enumeration of all active-owner subsets.
    left=[(u,w)]+[(u,v) for v in sorted({image(w,p) for p in bp}-{w})[:7]]
    right=[v for v,_ in neighbors.most_common(8)]
    right_index={v:j for j,v in enumerate(right)}
    inc={}
    for i,(u0,w0) in enumerate(left):
        for v,n in Counter((image(u0,a),image(w0,b)) for a,b in transforms).items():
            if v in right_index:inc[i,right_index[v]]=n
    aa={i:g-(i%4)*7 for i in range(8)}
    bb={j:g-(j%3)*11 for j in range(8)}
    answer,_=bound(m,g,aa,bb,inc)
    row=[sum(v for (ii,_),v in inc.items() if ii==i) for i in range(8)]
    col=[sum(v for (_,jj),v in inc.items() if jj==j) for j in range(8)]
    best=0
    for x in range(256):
        ix=[i for i in range(8) if x>>i&1]
        for y in range(256):
            jy=[j for j in range(8) if y>>j&1]
            z=(m-8)*g-sum(g-col[j] for j in range(8) if not (y>>j&1))
            z+=sum(g-row[i] for i in ix)
            z+=sum(v for (i,j),v in inc.items() if x>>i&1 and y>>j&1)
            z-=sum(aa[i] for i in ix)+sum(bb[j] for j in jy)
            best=max(best,z)
    require(answer==best,'physical multi-owner brute cut')
    return dict(small_controls=self_test(),sector=[640,640],owners_per_side=m,
        targets=m*g,physical_incidence=overlap_n,planted_capacities=[g,g],
        multi_owner_incidence_entries=len(inc),multi_owner_cut=answer,
        multi_owner_brute_subsets=256**2,
        naive_holes=m*g-2*g,exact_capacity_holes=holes,cut=cut,
        scope='Physical incidence with synthetic full-owner capacities; no new solutions.')

if __name__=='__main__':print(json.dumps(run(),indent=2))
