"""Bound the symmetry-saturated variable sheets on each named slice.

Each transformed ledger is internally disjoint. Different transformations may
overlap, so summing their contributions is an upper bound only.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_disjoint_sheets_audit import orbit_index
from global_checker_adaptive_stripe import action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from model import solved,step,group_actions

def main():
    start=monotonic()
    a,b=End(A),End(B)
    maps=[orbit_index(e,S[s])[0] for s,e in enumerate((a,b))]
    ranks=[{proj(p,S[s]):i for i,p in enumerate(e.core)} for s,e in enumerate((a,b))]
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    rt=[proj(p,S[0]) for p in b.trit]
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets=[(r['side'],bytes.fromhex(o['representative']))
             for r in plan['rows'] for o in r['color_orbits']]
    # Preimage of each named palette under each paired symmetry. Track
    # multiplicity: a symmetry is not automatically a distinct state.
    pre=Counter()
    for p,c in group_actions():
      ci=inv(c)
      for sid,(side,pal) in enumerate(targets):
        sites=[p[h] for h in S[side]]
        t=next(t for t in range(2) if set(sites)==set(S[t]))
        labels=dict(zip(sites,(ci[v] for v in pal)))
        x=bytes(colors[t].index(labels[h]) for h in S[t])
        pre[t,x,sid]+=1
    lookup=defaultdict(list)
    js=(0,1,2)
    for (side,pal,sid),n in pre.items():
      for j in (js if side==0 else (0,)):
        z=action(pal,inv(rt[j])) if side==0 else pal
        oid,t,_=maps[side][z]
        lookup[side,j,oid].append((sid,n,t))
    hist={(s,i):Counter(e.depth[81*c+i] for c in range(11520))
          for s,e in enumerate((a,b)) for i in range(81)}
    raw=gzip.open(ROOT/'results/global-checker-variable-sheets.tsv.gz','rt').read()
    meta=json.loads((ROOT/'results/global-checker-variable-sheets.json').read_text())
    assert sha256(raw.encode()).hexdigest()==meta['ledger_sha256']
    sums={D:[0]*len(targets) for D in (21,23)}
    for line in raw.splitlines():
        hx,ww,ii,jj=line.split('\t');x=bytes.fromhex(hx);i,j=int(ii),int(jj)
        xb=step(x,a.trit[i])
        for side,y,trit in ((0,x,j),(1,xb,0)):
            pal=bytes(colors[side].index(y[h]) for h in S[side])
            oid,t,sz=maps[side][pal]
            assert sz==11520
            for sid,n,target_t in lookup[side,trit,oid]:
                core=ranks[side][mul(inv(proj((a,b)[side].core[t],S[side])),
                                      proj((a,b)[side].core[target_t],S[side]))]
                fixed=(a.depth[81*core+i] if side==0 else b.depth[81*core+j])
                other=hist[1-side,j if side==0 else i]
                for D in (21,23):
                    sums[D][sid]+=n*sum(v for cost,v in other.items()
                                       if len(ww)+fixed+cost<=D)
    population=369600*11520*239500800
    assert population==1019744590233600000
    return dict(population_per_named_slice=population,symmetries=576,
        upper_by_budget={str(D):v for D,v in sums.items()},
        minimum_upper_by_budget={str(D):min(v) for D,v in sums.items()},
        maximum_upper_by_budget={str(D):max(v) for D,v in sums.items()},
        seconds=round(monotonic()-start,3),
        scope='Sum over 576 images, with multiplicity; an upper bound only. '
              'No deduplication across symmetries or historical novelty.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
