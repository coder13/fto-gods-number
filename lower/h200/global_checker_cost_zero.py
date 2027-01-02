"""Screen binary face-cost partitions before building weighted databases.

For each palette and set of free faces, count the rows reachable from any
goal without paying. A fully reachable palette contributes zero for every
target under that cost allocation.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from family_wave_mixed_incidence_verify import AS, BS
from model import frames, moves, require, solved

HERE=Path(__file__).resolve().parent
N=369600

def input_rows():
    rows=[]
    for sites in (AS,BS):
        index={v:i for i,v in enumerate(sites)}
        for m in moves:
            require(set(m[i] for i in sites)==set(sites),'palette invariance')
            rows.append([index[m[i]] for i in sites])
    rows.append([len(frames)])
    for sites in (AS,BS):
        colors=sorted({solved[i] for i in sites})
        require(len(colors)==4,'palette colours')
        for frame in frames:
            row=[colors.index(frame[i]) for i in sites]
            require(all(row.count(i)==3 for i in range(4)),'balanced goal')
            rows.append(row)
    return rows

def encode(rows):
    return '\n'.join(' '.join(map(str,r)) for r in rows)+'\n'

def run():
    data=encode(input_rows())
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'cost-zero'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'global_checker_cost_zero.cpp'),
                        '-o',str(exe)],check=True)
        result=subprocess.check_output([str(exe)],input=data,text=True)
    counts=[[-1]*256 for _ in range(2)]
    for line in result.splitlines():
        side,mask,n=map(int,line.split());require(counts[side][mask]==-1,'duplicate')
        counts[side][mask]=n
    for side in range(2):
        require(counts[side][255]==N and 0<counts[side][0]<=len(frames),'endpoints')
        for mask,n in enumerate(counts[side]):
            require(0<n<=N and all(counts[side][mask|1<<i]>=n for i in range(8)),
                    'monotone zero reachability')
    viable=[m for m in range(256) if counts[0][m]<N and counts[1][255^m]<N]
    return dict(palette_size=N,zero_reachable=counts,
                both_nontrivial_free_masks=viable,
                both_nontrivial_by_free_A_count={str(k):sum(m.bit_count()==k for m in viable)
                                                for k in range(9)},
                scope='Binary costs split between the two individual centre palettes. '
                      'Nontrivial zero sets do not establish useful additive pruning.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path)
    a=p.parse_args();r=run()
    if a.output:
        with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k!='zero_reachable'},indent=2))
