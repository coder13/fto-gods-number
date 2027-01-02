"""Compare a shared one-palette join to individual two-palette controls."""
from collections import Counter
from hashlib import sha256
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from family_wave import CONTROL
from global_palette import slot_for_hit
from model import allow, frames, moves, play, require, solved, step, tables
from palette_ledger import PaletteLedger, SITES
from positive import convert, stickers32
from run import fmt, parse, ways


def projection():
    rotations={convert.project(x):x for p in stickers32.frames()
               for x in (step(stickers32.SOLVED,p),)}
    phys={convert.move(name):bytes(p) for name,p in stickers32.moves().items()}
    native=convert.native
    cr=[9*native.index(solved[i])+i//8 for i in range(24)]
    ed=[9*f+3+(3-i//2-j//2) for (i,j),pair in zip(convert.edges,convert.facepairs)
        for f in pair]
    labels=[convert.edgeID.get(tuple(sorted([a,b])),255) for a in range(8) for b in range(8)]
    ct=[9*native.index(solved[i]-36)+6+i%3 for i in range(36,60)]
    return (b''.join(moves+frames)+b''.join(phys[i] for i in range(16))
            +b''.join(rotations[g] for g in frames)+bytes(native+cr+ed+labels+ct)+allow)


def key(x,side):
    def shape(k):
        names={}
        return fmt([names.setdefault(x[36+i],len(names)) for i in SITES[k]])
    return fmt([c-24 for c in x[24:36]])+shape(side)+shape(1-side)


def measure(root,join,checker,scrambles,d,r,side,recheck=None,export=False):
    require(0<=r<=6 and r<=d<=min(14,r+8) and side in (0,1) and scrambles,'settings')
    states=[play(solved,parse(s)) for s in scrambles]
    keys=[key(x,side) for x in states]
    require(len(set(k[:24] for k in keys))==len(keys),'duplicate projected group')
    raw=recheck or root/'raw'
    if not recheck:
        with raw.open('x') as f:
            subprocess.run([join,root/'model',str(d),str(r),str(side)],stdout=f,text=True,
                           input=''.join(k+'\n' for k in keys),check=True)
    start=perf_counter()
    with raw.open() as f:
        cmd=[checker,root/'check',str(side),str(d)]
        if export:cmd.extend([root/'answers','pairs' if export=='pairs' else 'forward'])
        proc=subprocess.run(cmd,stdin=f,
                            stdout=subprocess.PIPE,text=True,check=True)
    check_seconds=perf_counter()-start
    rows=iter(proc.stdout.splitlines())
    tag,count,t=next(rows).split()
    require(tag=='index' and int(count)==sum(ways(-1,i) for i in range(r+1)),'suffix count')
    hits=Counter()
    groups=[]
    for lane,x in enumerate(states):
        ledger=PaletteLedger(x[24:])
        for line in rows:
            tag,*v=line.split()
            if tag=='done':
                k,leaves,visits,num,elapsed,patterns,bodies,unique,reverse,retained=v
                require(k==keys[lane] and int(leaves)==ways(-1,d-r),'prefix count')
                groups.append(dict(scramble=scrambles[lane],prefixes=int(leaves),pairs=int(visits),
                          hits=int(num),seconds=float(elapsed),templates=int(patterns),
                          bodies=int(bodies),positions=int(unique),inverse=int(reverse),
                          inverse_lost_if_first_only=int(reverse)-int(retained)))
                break
            require(tag=='match','unexpected record')
            frame,w=int(v[0]),v[1]
            slot_for_hit(ledger,frame,parse(w),d)
            hits[lane,frame,w]+=1
        else:raise ValueError('truncated')
    require(next(rows,None) is None,'trailing data')
    digest=sha256()
    with raw.open('rb') as f:
        for buf in iter(lambda:f.read(1<<20),b''):
            digest.update(buf)
    return dict(depth=d,radius=r,side=side,suffix_rows=int(count),setup_seconds=float(t),
                receipt_sha256=digest.hexdigest(),model_sha256=sha256(tables()).hexdigest(),
                search_seconds=sum(q['seconds'] for q in groups),check_seconds=check_seconds,
                raw_hits=sum(q['hits'] for q in groups),control_hits=sum(hits.values()),
                hit_sha256=sha256(repr(sorted(hits.items())).encode()).hexdigest(),groups=groups)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--side',type=int,choices=[0,1],default=1)
    p.add_argument('--depth',type=int,default=11)
    p.add_argument('--radius',type=int,default=6)
    p.add_argument('--scrambles',nargs='+',default=CONTROL)
    p.add_argument('--reference',type=Path,help='family_wave.py JSON for the same controls')
    p.add_argument('--export',type=Path,help='write distinct forward states and verified solutions')
    p.add_argument('--pairs',action='store_true',help='export every path with its inverse instead')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--save',type=Path,help='keep all checked paths in a fresh file')
    g.add_argument('--recheck',type=Path,help='replay an existing file without searching')
    a=p.parse_args()
    if a.pairs and not a.export:p.error('--pairs requires --export')
    directory=a.directory.resolve()
    if a.save and a.export and a.save.resolve()==a.export.resolve():p.error('distinct outputs required')
    for path in (a.save,a.export):
        if path and path.exists():p.error('outputs must be new')
    target=a.save or a.export
    with TemporaryDirectory(dir=target.parent if target else directory) as tmp:
        root=Path(tmp)
        (root/'model').write_bytes(tables())
        (root/'check').write_bytes(projection())
        result=measure(root,directory/'join',directory/'checker',a.scrambles,a.depth,a.radius,
                       a.side,a.recheck,'pairs' if a.pairs else bool(a.export))
        if a.reference:
            ref=json.loads(a.reference.read_text())
            plan=ref['meta']['plan']
            require(plan['start']==0 and plan['end']==plan['shards'] and plan['depth']==a.depth and
                    ref['meta']['templates']==[PaletteLedger(play(solved,parse(s))[24:]).body(0).hex()
                                               for s in a.scrambles] and
                    ref['hit_sha256']==result['hit_sha256'] and ref['hits']==result['control_hits'],
                    'control mismatch')
        if a.save:a.save.hardlink_to(root/'raw')
        if a.export:a.export.hardlink_to(root/'answers')
        print(json.dumps(result,indent=2))


if __name__=='__main__':main()
