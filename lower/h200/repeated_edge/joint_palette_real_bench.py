"""Benchmark joint palette gates on archived real-solution prefixes."""
import argparse
from array import array
import gzip
import hashlib
import json
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import corner_edge_colour_pattern as cc
import edge_center_pattern as ec
from global_checker_free_index import colour_rank
from global_checker_index_residual import GAPS
from model import allow, corner_tree, group_actions, moves, play, step, require


def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bundle',type=Path);p.add_argument('bank',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--limit',type=int,default=0)
    p.add_argument('--order-test',action='store_true')
    a=p.parse_args()
    if a.output.exists() or a.limit<0:p.error('fresh output and nonnegative limit required')
    start=time.perf_counter()
    manifest=json.loads((a.bundle/'manifest.json').read_text())
    require(manifest['format']=='corner-palette-v1','bundle')
    files={n:(a.bundle/n).read_bytes() for n in manifest['sha256']}
    require(all(sha(b)==manifest['sha256'][n] for n,b in files.items()),'bundle hashes')
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    require(files['corners.bin']==b''.join(corners),'corner order')
    sites=manifest['sites'];colours=manifest['colours']
    require(tuple(sites)==tuple(cc.AS),'palette sites')
    def shorts(b):
        x=array('H');x.frombytes(b)
        if sys.byteorder!='little':x.byteswap()
        return x
    cs=shorts(files['corner-sym-u16le.bin'])
    side=shorts(files['side-corner-u16le.bin'])
    sp=files['palette-site-u8.bin'];sc=files['palette-colour-u8.bin']
    dist=files['distance-u8.bin'];action=files['side-action-u8.bin']
    low=[min(cs[i*288:(i+1)*288]) for i in range(11520)]
    reps={c:i for i,c in enumerate(c for c in range(11520) if low[c]==c)}
    ties=[[g for g in range(288) if cs[c*288+g]==low[c]] for c in range(11520)]
    def h(s):
        c=ci[s[:24]];pal=[colours.index(s[j]) for j in sites]
        rank=min(colour_rank(tuple(sc[g*4+pal[sp[g*12+j]]] for j in range(12)))
                 for g in ties[c])
        return dist[reps[low[c]]*369600+rank]
    def hs(s):
        return h(s),h(step(s,action[:60]).translate(action[60:]+bytes(196)))
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.read_text().splitlines()]
    starts=[];exact=[];rng=Random(20270101)
    with gzip.open(a.bank,'rt') as f:
        for line in f:
            r,i,w=line.split();w=tuple(int(c,16) for c in w)
            x=corners[int(i)]+bodies[int(r)]
            require(len(w)<=23 and play(x,w) in __import__('model').frames,'bank witness')
            if len(w)<15:continue
            if a.limit and len(exact)>=a.limit:break
            for changed in (0,1,3):
                prefix=list(w[:15-changed])
                while len(prefix)<15:
                    last=prefix[-1]
                    prefix.append(rng.choice([m for m in range(16) if allow[16*last+m]]))
                s=play(x,prefix)
                starts.append((s,prefix[-1]))
                if not changed:exact.append(s)
    require(starts and exact,'starts')
    controls=bytearray()
    for s,last in starts[:128]:
        controls.extend(s);controls.extend(hs(s))
    for s in exact[::max(1,len(exact)//128)]:
        require(max(hs(s))<=8,'known suffix bound')
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='fto-joint-real-') as tmp:
        d=Path(tmp)
        def put(n,b):(d/n).write_bytes(b)
        put('moves',b''.join(moves));put('syms',b''.join(p+c for p,c in group_actions()[::36]))
        put('corners',b''.join(corners));put('sites',bytes(ec.SITES)+bytes(cc.AS))
        put('colours',bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
        put('allow',allow);put('starts',b''.join(s+bytes([m]) for s,m in starts))
        for target,source in [('joint-cs','corner-sym-u16le.bin'),
                              ('joint-side','side-corner-u16le.bin'),
                              ('joint-dist','distance-u8.bin'),
                              ('joint-sp','palette-site-u8.bin'),
                              ('joint-sc','palette-colour-u8.bin')]:
            put(target,files[source])
        put('joint-sites',bytes(sites))
        put('joint-colours',bytes(colours.index(i) if i in colours else 255 for i in range(60)))
        put('joint-action',action);put('joint-controls',controls)
        for module in (ec,cc):
            exe=d/(module.__name__+'-build');table=d/(module.__name__+'-table')
            subprocess.run(['c++','-O3','-std=c++17',
                str(Path(module.__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
            module.build(exe,table)
            dest='edge_center_pattern.bin' if module is ec else 'corner_edge_colour_pattern.bin'
            table.rename(d/dest)
        exe=d/'bench'
        subprocess.run(['c++','-O3','-std=c++17',
            str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        setup=time.perf_counter()
        runs=json.loads(subprocess.check_output([str(exe),str(d)]+(["reorder"] if a.order_test else []),text=True))
    end=time.perf_counter()
    base=[r for r in runs if not r['joint']];joint=[r for r in runs if r['joint']]
    require(len(base)==3 and len(joint)==(6 if a.order_test else 3),'runs')
    require(len({tuple(r['nodes']) for r in joint})==1,'gate order nodes')
    require(len({tuple(r['nodes']) for r in base})==len({tuple(r['nodes']) for r in joint})==1,'repeat')
    result=dict(scope='Archived indexed positive solutions and deterministic perturbed prefixes. '
                      'Bounded DFS depths 15–18, CPU only. No global yield or A40 speedup.',
        bank_sha256=sha(a.bank.read_bytes()),bundle_manifest_sha256=sha((a.bundle/'manifest.json').read_bytes()),
        source_states=len(exact),starts=len(starts),exact_prefixes=len(exact),
        controls=len(controls)//62,known_suffix_checks=len(exact[::max(1,len(exact)//128)]),
        prepare_seconds=prepared-start,table_setup_seconds=setup-prepared,
        benchmark_seconds=end-setup,total_seconds=end-start,runs=runs,
        median_baseline_seconds=median(r['seconds'] for r in base),
        median_joint_seconds=median(r['seconds'] for r in joint),
        median_speed_ratio=median(r['seconds'] for r in base)/median(r['seconds'] for r in joint))
    if a.order_test:
        by_order={str(i):median(r['seconds'] for r in runs if r['order']==i) for i in range(3)}
        result['order_median_seconds']=by_order
        result['median_joint_seconds']=by_order['2']
        result['median_speed_ratio']=by_order['0']/by_order['2']
        result['scope']+=' Gate order 0 baseline, 1 baseline-first, 2 joint-first.'
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='runs'},indent=2))
if __name__=='__main__':main()
