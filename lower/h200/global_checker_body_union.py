"""Ingest complete body ledgers into the full paired-symmetry target schedule.

Each canonical key is body followed by corner. Count its orbit mass using
all transporters attaining the minimum; no freeness assumption is needed.
The result is relative to the specified frozen prior bodies only.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PILOT=ROOT/'upper/construct23/body_pilot'
sys.path.insert(0,str(HERE))
from model import corner_tree, frames, group_actions, play, solved
from inverse_six_test import conjugate
from global_checker_target_shards import AS, BS, body_at
from global_checker_target_schedule import load_edges
from extend23 import check

def digest(x):
    return hashlib.sha256(x).hexdigest()

def body_keys(body, actions):
    images=[bytes(body[j-24] for j in p[24:]).translate(c) for p,c in actions]
    low=min(images)
    return low,[i for i,v in enumerate(images) if v==low]

def corner_key(corner, ties, actions):
    # Only minimizers of the body can attain the full-state minimum.
    images=[bytes(c[corner[j]] for j in p[:24]) for p,c in (actions[i] for i in ties)]
    low=min(images)
    stabilizer=images.count(low)
    if not stabilizer or len(actions)%stabilizer:
        raise ValueError('invalid full stabilizer')
    return low,len(actions)//stabilizer,ties[images.index(low)]

def prior_bodies():
    prior=PILOT.parent/'residual23/local-bundle-manifest.json'
    bodies=[bytes.fromhex(r['body']) for r in json.loads(prior.read_text()).values()]
    folders=[PILOT/'neighbor6576-prefix5']+[PILOT/f'neighbor-rank{i}' for i in (1,2,3)]
    folders += [PILOT/'heldout204',PILOT/'multi-parent-run']
    folders += sorted((PILOT/'closure-six').glob('[0-5]'))
    bodies += [bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']) for p in folders]
    return bodies

def colour_rank(values, colours):
    from math import factorial
    counts=[3]*4
    rank=0
    for pos,value in enumerate(values):
        c=colours.index(value)
        for j in range(c):
            if counts[j]:
                counts[j]-=1
                ways=factorial(11-pos)
                for n in counts:ways//=factorial(n)
                rank+=ways
                counts[j]+=1
        if not counts[c]:raise ValueError('invalid centre palette')
        counts[c]-=1
    if any(counts):raise ValueError('incomplete palette')
    return rank

def schedule_body(body, edges):
    edge=body[:12]
    state=bytes(24)+body
    ranks=[]
    for sites in (AS,BS):
        colours=sorted({solved[i] for i in sites})
        ranks.append(colour_rank([state[i] for i in sites],colours))
    pair=369600*ranks[0]+ranks[1]
    if body_at(edge,pair)!=body:
        raise ValueError('body rank round trip')
    return edges[edge],pair

def run(folder, edge_index, output, provenance):
    start=time.monotonic()
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    assert len(actions)==576
    corners=sorted(corner_tree())
    assert len(corners)==11520
    corner_index={c:i for i,c in enumerate(corners)}
    edges={e:i for i,(e,_) in enumerate(load_edges(edge_index))}
    renames=[conjugate(p) for p,_ in group_actions()]
    scheduled={}
    prior={body_keys(b,actions)[0] for b in prior_bodies()}
    allkeys={}
    reports=[]
    for p in sorted((p for p in folder.iterdir() if p.is_dir() and p.name.isdigit()),key=lambda p:int(p.name)):
        body=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        low,ties=body_keys(body,actions)
        if low in prior:
            raise ValueError('body overlaps prior inventory')
        words=dict(l.split() for l in (p/'words.tsv').read_text().splitlines())
        if set(map(int,words))!=set(range(11520)):
            raise ValueError('incomplete body')
        edge_id,pair=schedule_body(low,edges)
        local={}
        for i,corner in enumerate(corners):
            s=corner+body
            w=tuple(int(c,16) for c in words[str(i)]) if words[str(i)]!='-' else ()
            if len(w)>23 or play(s,w) not in frames:
                raise ValueError('invalid native witness')
            check(s,w)  # independent geometric replay
            ck,mass,g=corner_key(corner,ties,actions)
            ci=corner_index[ck]
            solution=tuple(renames[g][m] for m in w)
            canonical=ck+low
            if play(canonical,solution) not in frames:
                raise ValueError('transported witness')
            target=(edge_id,pair,ci)
            candidate=(len(solution),solution,int(p.name),i,g)
            if target not in scheduled or candidate<scheduled[target]:
                scheduled[target]=candidate
            key=low+ck
            if key in local and local[key]!=mass:
                raise ValueError('inconsistent orbit mass')
            local[key]=mass
        fresh=sum(k not in allkeys for k in local)
        for k,m in local.items():
            if k in allkeys and allkeys[k]!=m:
                raise ValueError('inconsistent duplicate mass')
            allkeys[k]=m
        reports.append(dict(body=p.name,canonical_body=low.hex(),
            body_stabilizer=len(ties),edge_index=edge_id,centre_pair=pair,keys=len(local),new_keys=fresh,
            raw_mass=sum(local.values()),words_sha256=digest((p/'words.tsv').read_bytes())))
    if len(scheduled)!=len(allkeys):
        raise ValueError('schedule key collision')
    if output:
        import gzip
        with output.open('xb') as raw:
            with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as f:
                for (edge,pair,corner),(_,word,_,_,_) in sorted(scheduled.items()):
                    scramble=''.join(format(m,'x') for m in word) or '-'
                    f.write(f'{edge}\t{pair}\t{corner}\t{scramble}\n'.encode())
    if provenance:
        import gzip
        with provenance.open('xb') as raw:
            with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as f:
                for (edge,pair,corner),(_,_,source,source_corner,action) in sorted(scheduled.items()):
                    f.write(f'{edge}\t{pair}\t{corner}\t{source}\t{source_corner}\t{action}\n'.encode())
    return dict(reports=reports,prior_body_orbits=len(prior),
        distinct_keys=len(allkeys),raw_framed_mass=sum(allkeys.values()),
        rotation_classes=sum(allkeys.values())//12,
        seconds=round(time.monotonic()-start,3),
        scope='Full paired-symmetry orbit union of these bodies; disjoint from pinned prior bodies only. No global historical union or Lean linkage asserted.')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('edge_index',type=Path)
    ap.add_argument('--output',type=Path)
    ap.add_argument('--provenance',type=Path)
    args=ap.parse_args()
    print(json.dumps(run(args.folder,args.edge_index,args.output,args.provenance),indent=2))
