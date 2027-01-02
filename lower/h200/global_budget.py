"""A40 break-even targets and exact sizes for restricted symmetry searches."""
from collections import Counter
from fractions import Fraction
import json
from model import require
from symmetry_census import HERE, edge_groups, invert, corners, centres

R=HERE/'results'
SECONDS=30*24*3600


def strata():
    # For a fixed edge stabilizer H, invert the subgroup lattice on centre
    # colourings. A centre colouring with exact stabilizer K has |H|/|K|
    # images in this edge fibre. The remaining symmetry on corners is K.
    counts=Counter()
    distributions={h:Counter() for h in (3,4,6,8)}
    by_order=Counter()
    for H,n in edge_groups().items():
        for K,m in invert(H,centres).items():
            if not m:continue
            weight=Fraction(n*m*len(K),len(H))
            by_order[len(K)]+=weight
            pop=Counter()
            for J,k in invert(K,corners).items():
                pop[len(J)]+=Fraction(k*len(J),len(K))
            for h,p in pop.items():
                require(p.denominator==1,'nonintegral corner orbit')
                counts[h]+=weight*p
            for h,hist in distributions.items():
                cases=sum(p for t,p in pop.items() if t>=h)
                if cases:hist[int(cases)]+=weight
    old=json.loads((R/'symmetry-census.json').read_text())
    for actual,key in [(by_order,'body_classes_by_stabilizer'),(counts,'full_state_classes_by_stabilizer')]:
        require({str(k):v for k,v in actual.items() if v}==old[key],'independent census mismatch')
    out={}
    for h,hist in distributions.items():
        require(all(n.denominator==1 for n in hist.values()),'fractional families')
        states=sum(int(n)*k for k,n in hist.items())
        bodies=sum(map(int,hist.values()))
        require(states==sum(n for k,n in counts.items() if k>=h),'wrong symmetry slice')
        out[h]=dict(eligible_before_coverage=bodies,orbits_before_coverage=states,
                    families_by_orbits=dict(sorted((k,int(n)) for k,n in hist.items())),
                    seconds_per_orbit_before_coverage=SECONDS/states)
    return out


def summary():
    times=json.loads((R/'global-a40-time.json').read_text())['total']
    workload=json.loads((R/'global-workload.json').read_text())
    pairs=json.loads((R/'global-edge-pairs.json').read_text())
    sym=json.loads((R/'symmetry-census.json').read_text())
    states=sum(sym['full_state_classes_by_stabilizer'].values())
    require(states==workload['covered_state_orbits']+workload['unknown_state_orbits'],'wrong universe')
    audited={}
    for line in (R/'global-ring-strata.tsv').read_text().splitlines():
        k,pos,count,closed,partial=map(int,line.split())
        require(k not in audited and pos*k==count*48 and
                count<=sym['full_state_classes_by_stabilizer'][str(k)],'stratum mass')
        audited[k]=(pos,count,closed,partial)
    require(sum(t[0] for t in audited.values())==workload['positions_within_23'] and
            sum(t[1] for t in audited.values())==workload['covered_state_orbits'] and
            audited[1][2:]==(workload['complete_native'],workload['partially_covered']),
            'wrong coverage')
    ranges=strata()
    for h,row in ranges.items():
        left=row['orbits_before_coverage']-sum(t[1] for k,t in audited.items() if k>=h)
        families=row['eligible_before_coverage']-audited[h][2]
        require(0<=audited[h][3]<=families<=left,'unresolved stratum')
        row.update(remaining_orbits=left,remaining_families=families,
                   seconds_per_remaining_orbit=SECONDS/left if left else None)
    units={'billion':10**9,'million':10**6,'paired_edges':pairs['scan_edges'],
           'paired_palette_batches':pairs['scan_palette_batches'],
           'type_paired_batches':workload['type_paired_batches_before_coverage'],
           'separate_incomplete_families':workload['incomplete']}
    return dict(A40_hours=SECONDS//3600,seconds=SECONDS,
                early_stop_selected_only=int(SECONDS/times['mean_s']),
                seconds_allowed_per_unit={k:SECONDS/n for k,n in units.items()},
                explicit_orbits_per_second=workload['unknown_state_orbits']/SECONDS,
                symmetry_thresholds=ranges)


if __name__=='__main__':
    print(json.dumps(summary(),indent=2))
