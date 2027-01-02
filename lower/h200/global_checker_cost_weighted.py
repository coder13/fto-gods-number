"""Evaluate exact binary face-cost partition bounds on two centre palettes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import subprocess
import tempfile

from edge_center_pattern import center_rank, build as build_edge, project as edge_project
from family_wave_mixed_incidence_verify import AS, BS
from global_checker_cost_zero import HERE, N, encode, input_rows, run as zero_run
from model import frames, group_actions, moves, play, require, solved, step

def run(samples,seed):
    zero=zero_run();viable=zero['both_nontrivial_free_masks']
    masks=[[0]+viable,[0]+[255^m for m in viable]]
    data=encode(input_rows()+[[len(v),*v] for v in masks])
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);exe=d/'build';table=d/'tables'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'global_checker_cost_zero.cpp'),
                        '-o',str(exe)],check=True)
        subprocess.run([str(exe),str(table)],input=data,text=True,check=True)
        raw=table.read_bytes();require(len(raw)==sum(map(len,masks))*N,'table size')
        digest=hashlib.sha256(raw).hexdigest();tables=[];offset=0
        for j,side in enumerate(masks):
            block=[raw[offset+i*N:offset+(i+1)*N] for i in range(len(side))]
            require(all(t.count(0)==zero['zero_reachable'][j][m]
                        for t,m in zip(block,side)),'zero-cost reach cross-check')
            tables.append(block)
            offset+=len(side)*N
        edge_exe=d/'edge-build';edge_file=d/'edge-table'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'edge_center_pattern.cpp'),
                        '-o',str(edge_exe)],check=True)
        build_edge(edge_exe,edge_file)
        edge_table=edge_file.read_bytes()
        require(len(edge_table)==132*N,'edge table size')
    sites=(AS,BS)
    ordinary_max=max(max(tables[0][0]),max(tables[1][0]))
    pair_max=[max(a)+max(b) for a,b in zip(tables[0][1:],tables[1][1:])]
    # Each balanced palette can vary independently in the legal centre kernel.
    # This is an upper bound even without assuming that independence.
    global_max=max([ordinary_max]+pair_max)
    colors=[{c:i for i,c in enumerate(sorted({solved[j] for j in s}))} for s in sites]
    def index(s,side):return center_rank(tuple(colors[side][s[j]] for j in sites[side]))
    def scores(s):
        a,b=index(s,0),index(s,1)
        ordinary=max(tables[0][0][a],tables[1][0][b])
        additive=max([ordinary]+[x[a]+y[b] for x,y in zip(tables[0][1:],tables[1][1:])])
        return ordinary,additive
    actions=group_actions()
    def max_scores(s):
        a=b=e=0
        for p,c in actions:
            y=bytes(c[s[p[i]]] for i in range(60));u,v=scores(y)
            a=max(a,u);b=max(b,v);e=max(e,edge_table[edge_project(y)])
        return a,b,max(a,e),max(b,e)
    require(all(scores(f)==(0,0) for f in frames),'goal zero')
    rng=random.Random(seed);stats={}
    for depth in (8,12,16,18,20,22,23):
        hist=Counter();pruned=[0,0,0,0];strict=strong=0
        for _ in range(samples):
            word=[];last=-1
            for j in range(depth):
                m=rng.choice([i for i in range(16) if i%8!=last]);word.append(m);last=m%8
            s=play(solved,word);a,b,c,d=max_scores(s)
            require(a<=b and c<=d,'domination');hist[(a,b,c,d)]+=1
            strict+=b>a;strong+=d>c
            for i,v in enumerate((a,b,c,d)):pruned[i]+=v>23-depth
        stats[str(depth)]=dict(strict_improvements=strict,improvements_over_edge_center=strong,
                              pruned=pruned,max_scores=[max(x[i] for x in hist) for i in range(4)],
                              histogram={','.join(map(str,k)):n for k,n in sorted(hist.items())})
    for _ in range(16):
        s=play(solved,[rng.randrange(16) for _ in range(23)]);a,b=scores(s)
        for m in moves:
            u,v=scores(step(s,m));require(abs(a-u)<=1 and abs(b-v)<=1,'consistency')
    return dict(samples_per_depth=samples,seed=seed,transform_count=len(actions),
                viable_masks=viable,table_sha256=digest,depths=stats,
                ordinary_center_max=ordinary_max,additive_center_upper=global_max,
                pair_maxima=dict(zip(map(str,viable),pair_max)),
                columns=['ordinary palettes','palettes plus additive','ordinary plus edge-center',
                         'ordinary plus edge-center plus additive'],
                scope='Random nonrepeating-face walks, maxima over 576 symmetries. '
                      'No production runtime or full-state distance claim.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--samples',type=int,default=32)
    p.add_argument('--seed',type=int,default=230031);p.add_argument('--output',type=Path)
    a=p.parse_args();require(1<=a.samples<=10000,'sample count');r=run(a.samples,a.seed)
    if a.output:
        with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k!='depths'},indent=2))
    for d,v in r['depths'].items():print(d,{k:x for k,x in v.items() if k!='histogram'})
