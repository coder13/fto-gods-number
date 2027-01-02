"""Capacity with free trits and fully adaptive run prices."""
from hashlib import sha256
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent

def main():
    prices=ROOT/'results/global-checker-schedule-capacity.json'
    trits=ROOT/'results/global-checker-free-pair-capacity.json'
    p=json.loads(prices.read_text()); t=json.loads(trits.read_text())
    m=p['multiplicity_by_price']
    cumulative=t['free_trit_cumulative']
    h=[v-(cumulative[i-1] if i else 0) for i,v in enumerate(cumulative)]
    assert sum(h)==933120 and len(h)==len(m)
    assert t['oriented_palette_orbit_sizes']==[576]*24
    n=t['slice_population']; hard=t['minimum_hard_region']; edge_mass=369600*11520
    # A template fixes the locations of its f free trits. Price
    # multiplicities depend only on the counts of fixed/free positions,
    # so multiply their polynomials without choosing locations again.
    def extend(poly,weights):
        return [sum(poly[c-d]*weights[d] for d in range(1,min(len(weights)-1,c)+1))
                for c in range(22)]
    rows=[]
    for k in range(8,22):
        for f in range(k+1):
            poly=[1]+[0]*21
            for weights in [m]*(k-f)+[h]*f:poly=extend(poly,weights)
            raw=sum(poly)
            bound=min(raw,81**f*edge_mass)
            rows.append(dict(runs=k,free_trits=f,raw_upper=raw,states_upper=bound))
    by_free=[]
    for f in range(22):
        rr=[r for r in rows if r['free_trits']==f]
        if not rr:continue
        bound=max(r['states_upper'] for r in rr)
        by_free.append(dict(free_trits=f,states_upper=bound,
            necessary_templates_hard=(hard+bound-1)//bound,
            necessary_templates_full_minus_one=(n-1+bound-1)//bound))
    out=dict(source_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in (prices,trits)},
             slice_population=n,minimum_hard_region=hard,
             rows=rows,by_free=by_free,
             scope='One frame, initial board, all but f trits fixed, arbitrary '
                   'allocation of positive run prices with sum at most 21. '
                   'At least eight nonempty runs. Designated-side palette transport. '
                   'Counts overestimate distinct states and ignore the head-price gate.')
    (ROOT/'results/global-checker-budget-flexible-trits.json').write_text(
        json.dumps(out,indent=2)+'\n')
    for row in by_free[:7]:print(row)

if __name__=='__main__':main()
