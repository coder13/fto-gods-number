"""Reconcile a constructive near-wave against the frozen indexed target census.

The original non-gap inventory is assumed certified by the earlier census.
This audits the new witnesses, earlier indexed hits and symmetry accounting.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

from extend23 import check
from global_checker_body_union import body_keys, corner_key
from model import corner_tree, frames, group_actions, play, require

ROOT=Path(__file__).resolve().parents[2]
TOP=ROOT/'upper/construct23'
GAPS=ROOT/'lower/h200/results/global-return-gaps.tsv'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def audit(n):
    folder=TOP/'body_pilot'/f'near-wave{n}'
    plan=json.loads((folder/'plan.json').read_text())
    require(plan['round']==n and sha(GAPS.read_bytes())==plan['index_sha256']
            and sha((folder/'targets.tsv').read_bytes())==plan['targets_sha256'],
            'frozen inputs')
    gaprows=[l.split() for l in GAPS.read_text().splitlines()]
    corners=sorted(corner_tree())
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    require(len(corners)==11520 and len(actions)==576,'model sizes')
    targets=dict(l.split() for l in (folder/'targets.tsv').read_text().splitlines())
    words=dict(l.split() for l in (folder/'prefill.tsv').read_text().splitlines())
    for f in sorted(folder.glob('direct-*s.tsv')):
        for k,w in (l.split() for l in f.read_text().splitlines()):
            if k not in words or len(w)<len(words[k]):words[k]=w
    require(words.keys()==targets.keys(),'unresolved targets')
    # Earlier indexed hits, using the same cutoff as the producer.
    earlier=defaultdict(dict)
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',
              *sorted(TOP.glob('round*_hits.tsv'))]:
        m=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
        if m and int(m[1])>=n:continue
        for line in f.open():
            r,i,w=line.split();r,i=int(r),int(i)
            earlier[r][i]=w
    # Complete bodies explicitly used by the producer's selection rule.
    from global_checker_body_union import prior_bodies
    prior={body_keys(b,actions)[0] for b in prior_bodies()}
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',
              ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        prior.update(body_keys(bytes.fromhex(l.split()[0]),actions)[0] for l in f.open())
    for f in (TOP/'residual23/local-bundle-manifest.json',
              TOP/'body_pilot/waves-family-bundle/manifest.json',
              TOP/'body_pilot/waves-family-bundle63/manifest.json',
              *sorted((TOP/'body_pilot').glob('near-wave*/bundle/manifest.json')),
              *sorted((TOP/'body_pilot').glob('neighbor-wave*/bundle/manifest.json'))):
        if f.exists():
            prior.update(body_keys(bytes.fromhex(v['body']),actions)[0]
                         for v in json.loads(f.read_text()).values())
    # Completed earlier waves can be present without a bundle directory.
    for f in sorted((TOP/'body_pilot').glob('near-wave*/plan.json')):
        p=json.loads(f.read_text())
        if p['round']>=n:continue
        summary=f.with_name('summary.json')
        if summary.exists():
            done={v['row'] for v in json.loads(summary.read_text()) if not v['remaining']}
            prior.update(body_keys(bytes.fromhex(v['body']),actions)[0]
                         for v in p['rows'] if v['row'] in done)
    used=set();new_keys={};all_keys={};events=[];verified=0
    for row in plan['rows']:
        r=row['row'];b=bytes.fromhex(row['body'])
        require(gaprows[r][0]==b.hex(),'index body')
        low,ties=body_keys(b,actions)
        require(low not in prior and low not in used,'previous complete body overlap')
        require(low==b,'indexed body is not canonical')
        used.add(low)
        require(len(ties)==row['stabilizer'],'body stabilizer')
        gaps=set(map(int,gaprows[r][3:]))
        pending=set(row['pending'])
        require(pending==gaps-set(earlier[r]),'pending mismatch')
        def key(i):
            ck,mass,_=corner_key(corners[i],ties,actions)
            return low+ck,mass
        gapkeys={key(i)[0] for i in gaps}
        require(all(key(i)[0][36:]==corners[i] for i in gaps),
                'indexed gap is not a canonical corner')
        for i in gaps & earlier[r].keys():
            w=tuple(int(c,16) for c in earlier[r][i])
            require(len(w)<=23 and play(corners[i]+b,w) in frames,'earlier indexed solution')
            check(corners[i]+b,w)
        previous={key(i)[0] for i in gaps if i in earlier[r]}
        bodykeys={}
        for i in range(11520):
            k,mass=key(i)
            if k in bodykeys:require(bodykeys[k]==mass,'orbit mass')
            bodykeys[k]=mass
        require(not (bodykeys.keys() & all_keys.keys()),'duplicate body orbit')
        all_keys.update(bodykeys)
        local_new={}
        for i in sorted(pending):
            s=corners[i]+b;k=sha(s)
            require(k in targets and bytes.fromhex(targets[k])==s,'target identity')
            w=tuple(int(c,16) for c in words[k])
            require(len(w)<=23 and play(s,w) in frames,'native solution')
            check(s,w)
            verified+=1
            ck,mass=key(i)
            if ck in gapkeys-previous:
                local_new[ck]=mass
        require(gapkeys <= previous | local_new.keys(),'uncovered indexed gaps')
        for k,m in local_new.items():
            require(k not in new_keys,'duplicate new key')
            new_keys[k]=m
        events.append(dict(row=r,body=low.hex(),stabilizer=len(ties),
                           classes=len(bodykeys),raw_mass=sum(bodykeys.values()),
                           new_classes=len(local_new),new_raw_mass=sum(local_new.values())))
    require(verified==len(targets),'target count')
    mass=sum(all_keys.values());delta=sum(new_keys.values())
    require(mass%12==0 and delta%12==0,'rotation mass')
    return dict(round=n,complete_bodies=len(used),new_witnesses=verified,
                distinct_complete_classes=len(all_keys),complete_rotation_classes=mass//12,
                new_classes_vs_index=len(new_keys),new_rotation_classes_vs_index=delta//12,
                sources_sha256={f.name:sha(f.read_bytes()) for f in
                    [folder/'plan.json',folder/'targets.tsv',folder/'prefill.tsv',
                     *sorted(folder.glob('direct-*s.tsv')),GAPS]},
                rows=events,
                scope='New witnesses dual-replayed. Full bodies and novelty conditional on the '
                      'frozen non-gap census and prior indexed hits. Other historical partial '
                      'inventories are not deduplicated. No global coverage claim.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('round',type=int)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    result=audit(a.round)
    text=json.dumps(result,indent=2)+'\n'
    if a.output:
        with a.output.open('x') as f:f.write(text)
    print(json.dumps({k:v for k,v in result.items() if k not in ('rows','sources_sha256')},indent=2))
