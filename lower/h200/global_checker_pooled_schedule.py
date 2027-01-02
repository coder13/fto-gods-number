"""Bind the frozen pooled-family certificates to the global target schedule.

All source and transported scrambles are replayed natively. The archived Lean
family certificates supply the physical proof for the source families.
"""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

from global_checker_body_union import body_keys, corner_key, schedule_body
from global_checker_target_schedule import load_edges
from model import corner_tree, frames, group_actions, play, require
from extend23 import check, rename

ROOT=Path(__file__).resolve().parents[2]
PILOT=ROOT/'upper/construct23/body_pilot'

def digest(b):
    return sha256(b).hexdigest()

def run(edge_path,stage):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    start=time.monotonic()
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    renames=[tuple(rename(p,range(16))) for p,_ in group_actions()]
    corners=sorted(corner_tree())
    corner_ids={c:i for i,c in enumerate(corners)}
    edges={e:i for i,(e,_) in enumerate(load_edges(edge_path))}
    edge_stab=dict(load_edges(edge_path))
    require(len(corners)==11520 and len(actions)==576,'domain sizes')
    inventory=json.loads((PILOT/f'pooled-family-inventory{stage}.json').read_text())
    expected={r['row']:r for r in inventory['details']}
    audit_path=PILOT/f'pooled-union{stage}-audit.json'
    if audit_path.exists():
        audit=json.loads(audit_path.read_text())
        require(audit['families']==stage and
                digest((PILOT.parent/f'PooledFamilies{stage}.lean').read_bytes())==
                audit['source_sha256'],'pooled Lean union source')
    seen_bodies=set(); rows=[]; totals=[0,0]; masses=[0,0]
    for folder in bundles(stage):
        manifest=json.loads((folder/'manifest.json').read_text())
        for label,rec in manifest.items():
            n=int(label)
            body=bytes.fromhex(rec['body'])
            low,ties=body_keys(body,actions)
            require(low not in seen_bodies,'duplicate body orbit')
            seen_bodies.add(low)
            require(low[:12] in edges,'canonical edge')
            edge_id,pair=schedule_body(low,edges)
            nonfree=int(edge_stab[low[:12]]>1)
            raw=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
            lean=gzip.decompress((folder/f'Family{label}.lean.gz').read_bytes())
            require(digest(raw)==rec['ledger_sha256'] and digest(lean)==rec['lean_sha256'],
                    'archived source hashes')
            lines=raw.decode().splitlines()
            require(lines[0]=='FTO1 '+body.hex() and len(lines)==11521,'ledger shape')
            local={}; schedule_hash=sha256()
            for i,(corner,line) in enumerate(zip(corners,lines[1:])):
                word=tuple(int(c,16) for c in line) if line!='-' else ()
                require(len(word)<=23 and all(m<16 for m in word) and
                        play(corner+body,word) in frames,'source replay')
                ck,mass,g=corner_key(corner,ties,actions)
                ci=corner_ids[ck]
                v=tuple(renames[g][m] for m in word)
                require(play(ck+low,v) in frames,'transport replay')
                if i in (0,5759,11519):
                    check(corner+body,word)
                    check(ck+low,v)
                if ci in local:
                    require(local[ci]==mass,'orbit mass')
                else:
                    local[ci]=mass
                # Hash every source-to-target binding, including repeated targets.
                schedule_hash.update(f'{i}:{ci}:{g}:'.encode()+bytes(v)+b'\n')
            ref=expected.pop(n)
            require(len(local)==ref['full_state_orbits'] and len(ties)==ref['stabilizer'],
                    'inventory orbit count')
            mass=sum(local.values())
            require(mass==ref['raw_framed_states'],'inventory raw mass')
            totals[nonfree]+=len(local);masses[nonfree]+=mass
            rows.append(dict(source=n,body=low.hex(),edge_index=edge_id,centre_pair=pair,
                nonfree=bool(nonfree),body_stabilizer=len(ties),targets=len(local),
                raw_framed_mass=mass,ledger_sha256=digest(raw),lean_sha256=digest(lean),
                bindings_sha256=schedule_hash.hexdigest()))
    require(not expected and len(rows)==stage,'inventory completeness')
    require(sum(totals)==inventory['full_state_orbits'] and
            sum(masses)==inventory['raw_framed_states'],'union reconciliation')
    return dict(stage=stage,free_targets=totals[0],nonfree_targets=totals[1],
        free_raw_framed_mass=masses[0],nonfree_raw_framed_mass=masses[1],
        bodies=rows,seconds=round(time.monotonic()-start,3),
        scope='Exact pooled-family union only. All source and transported native scrambles '
              'replayed, with geometric replay at three ranks per body. Lean source hashes checked; archived Lean compilation is separate. '
              'No overlap claim against other partial inventories.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edges',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--stage',type=int,default=110)
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    result=run(a.edges,a.stage)
    if a.check:
        frozen=json.loads(a.output.read_text())
        require({k:v for k,v in result.items() if k!='seconds'}==
                {k:v for k,v in frozen.items() if k!='seconds'},'schedule report mismatch')
    else:
        with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print({k:v for k,v in result.items() if k!='bodies'})
