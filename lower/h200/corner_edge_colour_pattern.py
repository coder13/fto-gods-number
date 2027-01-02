"""Probe a corner + one edge + one centre-colour projected distance."""
import argparse
import hashlib
import json
import mmap
from operator import itemgetter
from pathlib import Path
import random
import subprocess
import tempfile
from time import perf_counter

from corner_edge_pattern import CORNER_INDEX, CORNERS
from edge_center_pattern import (build as build_edge, project as edge_project,
                                 SITES as EDGE_SITES, COLORS as EDGE_COLOURS)
from family_wave_mixed_incidence_verify import AS
from model import allow, frames, group_actions, moves, play, require, solved, step

HERE=Path(__file__).resolve().parent
MASKS={m:i for i,m in enumerate(x for x in range(4096) if x.bit_count()==3)}
SIZE=11520*12*220

def project(s):
    mask=sum((s[j]==36)<<i for i,j in enumerate(AS))
    return (CORNER_INDEX[s[:24]]*12+s.index(24,24,36)-24)*220+MASKS[mask]

def build(binary,table):
    rows=[[m[24+i]-24 for i in range(12)] for m in moves]
    rows += [[AS.index(m[j]) for j in AS] for m in moves]
    rows.append([len(CORNERS)])
    gets=[itemgetter(*m[:24]) for m in moves]
    for c in CORNERS:rows.append([CORNER_INDEX[bytes(get(c))] for get in gets])
    rows.append([len(frames)])
    for f in frames:
        mask=sum((f[j]==36)<<i for i,j in enumerate(AS))
        rows.append([CORNER_INDEX[f[:24]],f.index(24,24,36)-24,mask])
    data='\n'.join(' '.join(map(str,r)) for r in rows)+'\n'
    subprocess.run([str(binary),str(table)],input=data,text=True,check=True)

def make_starts(seed,nstarts):
    rng=random.Random(seed);starts=[]
    for _ in range(nstarts):
        word=[];last=-1
        for j in range(15):
            m=rng.choice([i for i in range(16) if last<0 or allow[16*last+i]])
            word.append(m);last=m
        starts.append((play(solved,word),last))
    return starts

def search_probe(cc,ec,seed,nstarts):
    """Matched bounded DFS trees. Times describe this Python harness only."""
    actions=group_actions()[::36];starts=make_starts(seed,nstarts)
    def trial(combined):
        counts=[0]*4;checks=0
        def visit(s,last,depth):
            nonlocal checks
            counts[depth-15]+=1
            if depth>=15:
                budget=23-depth
                for p,c in actions:
                    y=bytes(c[s[p[i]]] for i in range(60));checks+=1
                    if ec[edge_project(y)]>budget or (combined and cc[project(y)]>budget):return
            if depth==18:return
            for m in range(16):
                if allow[16*last+m]:visit(step(s,moves[m]),m,depth+1)
        t=perf_counter()
        for s,last in starts:visit(s,last,15)
        return dict(nodes_by_depth=counts,transformed_checks=checks,seconds=perf_counter()-t)
    # Reverse order on the second repetition to expose warm-cache effects.
    first=[trial(False),trial(True)];second=[trial(True),trial(False)]
    require(first[0]['nodes_by_depth']==second[1]['nodes_by_depth'] and
            first[1]['nodes_by_depth']==second[0]['nodes_by_depth'],'repeat tree')
    return dict(starts=nstarts,start_depth=15,last_depth=18,symmetries=16,
                baseline=[first[0],second[1]],combined=[first[1],second[0]],
                scope='Bounded Python DFS harness, not production solver throughput.')

def native_probe(root,seed,nstarts):
    """The same bounded trees in C++, with file-backed table construction excluded."""
    def put(name,b):(root/name).write_bytes(b)
    put('moves',b''.join(moves));put('syms',b''.join(p+c for p,c in group_actions()[::36]))
    put('corners',b''.join(CORNERS));put('sites',bytes(EDGE_SITES)+bytes(AS))
    put('colours',bytes(EDGE_COLOURS.index(i) if i in EDGE_COLOURS else 255 for i in range(60)))
    put('allow',allow);put('starts',b''.join(s+bytes([m]) for s,m in make_starts(seed,nstarts)))
    exe=root/'bench'
    subprocess.run(['c++','-O3','-std=c++17',str(HERE/'corner_edge_colour_bench.cpp'),
                    '-o',str(exe)],check=True)
    result=json.loads(subprocess.check_output([str(exe),str(root)],text=True))
    for b in (0,3,5,6):
        runs=[x for x in result if x['mode']==b]
        require(len({(tuple(x['nodes']),x['checks']) for x in runs})==1,'native repeats')
    return dict(starts=nstarts,start_depth=15,last_depth=18,symmetries=16,runs=result,
                modes={'0':'edge-centre only','3':'corner at depths 15–17',
                       '5':'corner at depth 16 only','6':'corner at depths 16–17'},
                scope='Native bounded DFS harness. Times exclude compilation and table construction.')

def run(samples,seed,depths,full_symmetry,probe,probe_starts,native):
    rng=random.Random(seed)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for name,builder in [('corner_edge_colour_pattern',build),('edge_center_pattern',build_edge)]:
            exe=root/name
            subprocess.run(['c++','-O3','-std=c++17',str(HERE/(name+'.cpp')),'-o',str(exe)],check=True)
            builder(exe,root/(name+'.bin'))
        with (root/'corner_edge_colour_pattern.bin').open('rb') as f, \
             (root/'edge_center_pattern.bin').open('rb') as g, \
             mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as cc, \
             mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as ec:
            require(len(cc)==SIZE,'table size')
            def h(s):return cc[project(s)],ec[edge_project(s)]
            require(all(h(f)==(0,0) for f in frames),'goals')
            # Enumerate actual short scrambles independently of the table builder.
            shallow_counts=[cc[:].count(d) for d in range(4)]
            seen=set(frames);layer=set(frames);projection={project(s) for s in seen}
            require(len(projection)==shallow_counts[0],'zero layer')
            for depth in range(1,4):
                layer={step(s,m) for s in layer for m in moves}-seen;seen.update(layer)
                ids={project(s) for s in layer}-projection
                require(all(cc[i]==depth for i in ids) and len(ids)==shallow_counts[depth],
                        'independent shallow projection')
                projection.update(ids)
            for _ in range(100):
                s=play(solved,[rng.randrange(16) for _ in range(23)]);a,b=h(s)
                for m in moves:
                    c,d=h(step(s,m));require(abs(a-c)<=1 and abs(b-d)<=1,'consistency')
            actions=group_actions() if full_symmetry else group_actions()[::36];stats={}
            for depth in depths:
                pruned=[0,0,0];strict=0;maxima=[0,0,0]
                for _ in range(samples):
                    word=[];last=-1
                    for j in range(depth):
                        m=rng.choice([i for i in range(16) if i%8!=last]);word.append(m);last=m%8
                    s=play(solved,word);a=b=0
                    for p,c in actions:
                        x,y=h(bytes(c[s[p[i]]] for i in range(60)))
                        a=max(a,x);b=max(b,y)
                    vals=(a,b,max(a,b));strict+=a>b
                    for i,v in enumerate(vals):
                        maxima[i]=max(maxima[i],v);pruned[i]+=v>23-depth
                stats[str(depth)]=dict(pruned=pruned,strict_over_edge_center=strict,maxima=maxima)
            py=search_probe(cc,ec,seed,probe_starts) if probe else None
            nat=native_probe(root,seed,probe_starts) if native else None
            if py and nat:
                for mode,label in ((0,'baseline'),(3,'combined')):
                    require(next(x['nodes'] for x in nat['runs'] if x['mode']==mode)==
                            py[label][0]['nodes_by_depth'],'native/Python tree')
            return dict(samples_per_depth=samples,seed=seed,symmetries=len(actions),
                        independent_shallow_depth=3,
                        table_sha256=hashlib.sha256(cc).hexdigest(),entries=SIZE,
                        columns=['corner-edge-colour','edge-centre','maximum'],depths=stats,
                        search_probe=py,native_probe=nat,
                        scope='Sampled walk pruning only. Both projections use all solved frames.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--samples',type=int,default=64)
    p.add_argument('--seed',type=int,default=230032);p.add_argument('--output',type=Path)
    p.add_argument('--depths',type=int,nargs='+',default=[10,12,14,16,18,20,22])
    p.add_argument('--all-symmetries',action='store_true')
    p.add_argument('--search-probe',action='store_true')
    p.add_argument('--native-probe',action='store_true')
    p.add_argument('--probe-starts',type=int,default=256)
    a=p.parse_args();require(1<=a.samples<=10000 and 1<=a.probe_starts<=50000 and
                             all(0<=d<=23 for d in a.depths),
                             'sample parameters')
    r=run(a.samples,a.seed,a.depths,a.all_symmetries,a.search_probe,a.probe_starts,a.native_probe)
    if a.output:
        with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps(r,indent=2))
