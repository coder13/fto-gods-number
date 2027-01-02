"""Overlay independently replayed positive receipts on an indexed residual."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from global_checker_index_residual import GAPS
from global_checker_body_union import body_keys
from extend23 import check
from model import corner_tree, frames, group_actions, play, require


def generate(base, overlays):
    report=json.loads((base/'report.json').read_text())
    raw=gzip.decompress((base/'remaining.tsv.gz').read_bytes())
    require(sha256(raw).hexdigest()==report['remaining_sha256'],'base digest')
    pending={tuple(map(int,l.split())) for l in raw.decode().splitlines()}
    require(len(pending)==report['remaining_classes'],'base count')
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.open()]
    corners=sorted(corner_tree())
    acts=[(p,c+bytes(196)) for p,c in group_actions()]
    fixes={}
    def mass(r,i):
        if r not in fixes:
            _,ids=body_keys(bodies[r],acts)
            fixes[r]=[acts[g] for g in ids]
        x=corners[i]
        stab=sum(bytes(c[x[j]] for j in p[:24])==x for p,c in fixes[r])
        require(stab and 576%stab==0,'stabilizer')
        return 576//stab
    left_mass=report['remaining_raw_mass']
    stats=[]
    for folder in overlays:
        data=gzip.decompress((folder/'transfers.tsv.gz').read_bytes())
        meta=json.loads((folder/'report.json').read_text())
        require(sha256(data).hexdigest()==meta['transfers_sha256'],'overlay digest')
        seen=set()
        for l in data.decode().splitlines():
            r,i,w,*_=l.split()
            k=int(r),int(i)
            require(k not in seen,'duplicate overlay row')
            seen.add(k)
            s=corners[k[1]]+bodies[k[0]]
            v=tuple(int(c,16) for c in w)
            require(len(v)<=23 and play(s,v) in frames,'native solution')
            check(s,v)
        require(len(seen)==meta['added'],'overlay count')
        fresh=seen&pending
        left_mass-=sum(mass(r,i) for r,i in fresh)
        pending-=fresh
        stats.append(dict(source=folder.name,sha256=meta['transfers_sha256'],
                          checked=len(seen),new=len(fresh)))
    require(left_mass>=0 and left_mass%12==0,'mass')
    rows=Counter(r for r,i in pending)
    closed=sorted(set(range(len(bodies)))-set(rows)-set(report['complete_rows']))
    raw=''.join(f'{r}\t{i}\n' for r,i in sorted(pending)).encode()
    result=dict(base_sha256=report['remaining_sha256'],overlays=stats,
                remaining_classes=len(pending),unresolved_bodies=len(rows),
                newly_complete_rows=closed,remaining_raw_mass=left_mass,
                remaining_rotation_mass=left_mass//12,remaining_sha256=sha256(raw).hexdigest(),
                scope='Frozen indexed non-gap assumption plus replayed indexed hits and '
                      'these overlays. Other historical partial inventories excluded.')
    return result,raw


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('output',type=Path)
    p.add_argument('overlays',type=Path,nargs='+')
    a=p.parse_args()
    report,raw=generate(a.base,a.overlays)
    a.output.mkdir(exist_ok=False,parents=True)
    (a.output/'remaining.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
