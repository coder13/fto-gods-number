"""Validate aggregate coverage and distinguish unclosed families from scan inputs."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import tarfile
from global_gate_screen import full_bodies
from global_gaps import selected, starts
from inverse_six_test import options, inverted
from neighbor_seeds import canonical, transform_body
from model import require, solved
from run import ways

R=Path(__file__).resolve().parent/'results'


def timings():
    path=R/'runpod-a40/depth23.tar.gz'
    require(sha256(path.read_bytes()).hexdigest()=='c13b67db443e9185c2ce879f7ec77304248c4672b5797a3fb3a0e5ebc56430ac','timing archive')
    with tarfile.open(path) as t:
        log=t.extractfile('depth23b.log').read().decode().splitlines()
    rows=[line.split() for line in log if line.startswith('progress 1245 23 ')]
    times={int(v[3]):float(v[-1]) for v in rows}
    require([i for i in times if i>=24]==[24,48,72,96],'benchmark windows')
    return (times[96]-times[24])/72


def summary():
    raw=json.loads((R/'symmetry-census.json').read_text())
    pairs=json.loads((R/'global-edge-pairs.json').read_text())
    types=json.loads((R/'global-pair-types.json').read_text())['totals']
    require(types['old']==pairs['scan_palette_batches'] and
            types['new']+types['saved']==types['old'],'inverse scheduling counts')
    lines=(R/'global-ring-counts.txt').read_text().splitlines()
    data={s[0]:tuple(map(int,s[1:])) for s in map(str.split,lines)}
    total=sum(raw['body_classes_by_stabilizer'].values())
    total_classes=sum(raw['full_state_classes_by_stabilizer'].values())
    total_positions=sum((48//int(k))*n for k,n in raw['full_state_classes_by_stabilizer'].items())
    require(total==pairs['all_bodies'] and total_positions==31408133379194880000000,'universe')
    old=json.loads((R/'direct-account.json').read_text())
    require(data['prior'][2]==old['within_23_mod_rotations'] and
            data['prior'][3]+sum(old['remaining_full_state_classes_by_stabilizer'].values())==total_classes,
            'old census overlap')
    require(data['catalogue'][2]==old['complete_family_positions'],'old full coverage')
    known=full_bodies()
    complete={}
    for line in (R/'global-ring-completed.tsv').read_text().splitlines():
        text,h,label=line.split()
        b=bytes.fromhex(text)
        require(b not in complete and canonical(b)[0]==b and
                sum(transform_body(b,g)==b for g in range(576))==int(h),'bad orbit')
        require(label==('original' if b in known else 'derived'),'provenance')
        complete[b]=int(h)
    touched,done,positive,nclass=data['union']
    require(known<=complete.keys() and done==len(complete) and done<=touched<=total,'family count')
    earlier={bytes.fromhex(l.split()[0]) for l in
             (R/'global-inverse-completed.tsv').read_text().splitlines()}
    records=[json.loads(line) for line in (R/'global-gaps-proofs.jsonl').read_text().splitlines()]
    proved={bytes.fromhex(x['body']) for x in records}
    middle={bytes.fromhex(l.split()[0]) for l in
            (R/'global-gaps-completed.tsv').read_text().splitlines()}
    new=[json.loads(line) for line in (R/'global-ring-proofs.jsonl').read_text().splitlines()]
    ring={bytes.fromhex(x['body']) for x in new}
    require(len(proved)==len(records) and len(ring)==len(new)
            and all(x['positions']==11520 for x in records+new)
            and earlier<=middle<=complete.keys() and proved==middle-earlier
            and ring==complete.keys()-middle,'family proof set')
    targets=[x for x,_,_ in starts(R/'global-gaps-targets.tsv')]
    before={targets[int(line.split()[0][3:])] for line in
            (R/'global-gaps-pending.tsv').read_text().splitlines()}
    groups={x[24:] for x in before}
    after=selected(R/'global-ring-gaps.tsv',8)
    require(groups-ring==groups.intersection(after),'missing family in gap report')
    left={x for b in groups-ring for x in after[b]}
    require(left<=before,'previous coverage lost')
    mono={b for b in complete if options(solved[:24]+b)==1}
    opposite={b:canonical(inverted(solved[:24]+b)[24:])[0] for b in mono}
    require(all(opposite.get(t)==b for b,t in opposite.items()),'unpaired covered monochrome')
    ms=Counter(complete[b] for b in complete if b not in known)
    elapsed=timings()
    hours=elapsed*ways(-1,4)/3600
    return dict(total_families=total,complete_native=done,new_complete_by_stabilizer=dict(sorted(ms.items())),
                gap_families_lean=len(proved),ring_families_lean=len(ring),
                previous_batch_pending=len(left),previous_batch_open_families=len(groups-ring),
                near_complete_families_by_missing_orbits=dict(sorted(Counter(map(len,after.values())).items())),
                incomplete=total-done,partially_covered=touched-done,untouched=total-touched,
                monochrome_already_paired=sum(t!=b for b,t in opposite.items())//2,
                positions_within_23=positive,unknown_positions=total_positions-positive,
                covered_state_orbits=nclass,unknown_state_orbits=total_classes-nclass,
                paired_scan_inputs_before_coverage=pairs['scan_bodies'],
                paired_palette_batches_before_coverage=pairs['scan_palette_batches'],
                type_paired_batches_before_coverage=types['new'],
                sample_seconds_per_opening=elapsed,normal_openings_without_symmetry=ways(-1,4),
                extrapolated_A40_hours_without_symmetry_per_full_scan=hours,
                extrapolated_A40_hours_separate=(total-done)*hours,
                extrapolated_A40_hours_bidirectional=pairs['scan_bodies']*hours,
                scenario_A40_hours_if_batch_costs_one_full_scan=types['new']*hours)


if __name__=='__main__':print(json.dumps(summary(),indent=2))
