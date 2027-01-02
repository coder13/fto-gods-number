"""Cross-check the one-route counts, including the unexpanded, disjoint rows."""
import argparse
import json
from pathlib import Path
from global_gaps import ROOT as R, selected
from model import moves, require, solved, step
from neighbor_seeds import canonical, transform_body


def bodies(file):
    lines = file.read_text().splitlines()
    result = {bytes.fromhex(line.split()[0]):int(line.split()[1]) for line in lines}
    require(len(lines)==len(result),'duplicate complete body')
    return result


def report(d):
    base = json.loads((R/'global-refresh-report.json').read_text())
    old = bodies(R/'global-refresh-completed.tsv')
    done = bodies(d/'completed.tsv')
    require(len(old)==base['complete_native'] and old.items()<=done.items(),'lost complete bodies')
    ball = {solved[24:]}
    levels = []
    for r in range(5):
        if r:
            ball |= {canonical(step(solved[:24]+x,m)[24:])[0] for x in ball for m in moves}
        require(ball<=done.keys(),'missing radius family')
        levels.append(dict(radius=r, families=len(ball), new=len(ball-old.keys()),
                           positions=sum(11520*(48//done[b]) for b in ball)))
    for b in ball | (done.keys()-old.keys()):
        require(b==canonical(b)[0] and done[b]==sum(transform_body(b,g)==b for g in range(576)),
                'canonicalization')
    lines = (d/'counts.txt').read_text().splitlines()
    def values(label):
        row, = [row for row in lines if row.startswith(label+' ')]
        return list(map(int,row.split()[1:]))
    touched,complete,positive,classes = values('union')
    disjoint,zero,mass,extra = values('disjoint')
    require(zero==0 and mass==extra*48 and complete==len(done),'disjoint arithmetic')
    checks = [row.split() for row in lines if row.startswith('level ')]
    total = orbits = 0
    for label,file,depth,bs,count,off,rows,pr,prior,oth,skipped,sp,special,si,simple in checks:
        require((bs,off,pr,oth,sp,si)==('bodies','offered','prior','other_root','special','simple')
                and int(count)==sum(map(int,[prior,skipped,special,simple])),'level arithmetic')
        total += int(simple)
        orbits += int(rows)*int(simple)
    require((total,orbits)==(disjoint,extra) or disjoint==extra==0,'unexpanded families')
    census = json.loads((R/'symmetry-census.json').read_text())['full_state_classes_by_stabilizer']
    strata = {}
    for line in (d/'strata.tsv').read_text().splitlines():
        k,p,n,c,q = map(int,line.split())
        require(p*k==48*n and k not in strata and n<=census[str(k)],'stratum')
        strata[k] = n,c,q
    require(sum(n for n,c,q in strata.values())==classes and
            sum(n*(48//k) for k,(n,c,q) in strata.items())==positive and
            strata[1][1:]==(complete,touched-complete) and strata[1][0]+extra<=census['1'],'mass')
    thresholds = {}
    for key,v in json.loads((R/'global-budget.json').read_text())['symmetry_thresholds'].items():
        h = int(key)
        left = v['orbits_before_coverage']-sum(row[0] for k,row in strata.items() if k>=h)
        pending = v['eligible_before_coverage']-strata[h][1]
        require(0<=pending<=left,'symmetry threshold')
        thresholds[h] = dict(remaining_orbits=left,remaining_families=pending)
    before = selected(R/'global-refresh-gaps.tsv',128)
    after = selected(d/'gaps.tsv',128)
    require(all(b in done or (b in after and set(after[b])<=set(rows)) for b,rows in before.items()),
            'lost partial results')
    touched += disjoint
    positive += mass
    classes += extra
    total = base['total_families']
    gain = positive-base['positions_within_23']
    require(gain>=0 and classes>=base['covered_state_orbits'] and touched<=total,'coverage')
    return dict(total_families=total,complete_native=complete,incomplete=total-complete,
                partially_covered=touched-complete,untouched=total-touched,
                positions_within_23=positive,unknown_positions=base['unknown_positions']-gain,
                covered_state_orbits=classes,unknown_state_orbits=sum(census.values())-classes,
                added_since_refresh=gain,symmetry_thresholds=thresholds,
                near_complete_families=len(after),near_complete_gaps=sum(map(len,after.values())),
                solved_body_ball=levels,additional_complete_outside_ball=sorted(
                    b.hex() for b in done.keys()-old.keys()-ball))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    print(json.dumps(report(parser.parse_args().folder),indent=2))
