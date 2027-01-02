"""Optimize a search heuristic over all legal native bodies, without excluding any word."""
import argparse
from collections import Counter
from functools import cache
import json
from pathlib import Path
import subprocess
import tempfile

from coverage_probe import selected_bodies
from model import group_actions, literals, GEN, parity, require, solved, step
from pair_walk_order import tables, INDEX, ways
from symmetric import orbit

HERE = Path(__file__).resolve().parent
PARTS = [orbit(i) for i in (36,45)]
COLORS = [sorted({solved[j] for j in part}) for part in PARTS]


def numerator(b, t):
    return sum(t[b[i-24], b[j-24]][-1][INDEX[i,j]]
               for i in range(24,36) for j in range(36,60))


def write_actions(f):
    groups = {}
    for p,c in group_actions():
        row=tuple(v-24 for v in p[24:36])
        groups.setdefault(row,{})[c.index(24)-24]=[x-24 for x in c[24:36]]
    require(len(groups)==48 and all(len(m)==12 for m in groups.values()),'edge actions')
    for row,labels in sorted(groups.items()):
        print(*row,file=f)
        for x in range(12):
            print(*labels[x],file=f)


def prepare(t,f):
    write_actions(f)
    # A score term at destination (i,j) pulls labels from (p[i],p[j]).
    # Verify exact invariance for the generators, including palette exchanges.
    gen=literals(GEN)
    for p,c in zip(gen[:6],gen[6:12]):
        for (i,j),k in INDEX.items():
            for a,b in t:
                require(t[c[a],c[b]][-1][k]==t[a,b][-1][INDEX[p[i],p[j]]],
                        'marginal not invariant')
    for i in range(24,36):
        for a in range(24,36):
            for part,colors in zip(PARTS,COLORS):
                for j in part:
                    print(*(t[a,b][-1][INDEX[i,j]] for b in colors),file=f)


def decode(edge, x, y):
    row=bytearray.fromhex('00'*36)
    row[:12]=bytes(int(c,16)+24 for c in edge)
    require(sorted(row[:12])==list(range(24,36)) and not parity(row[:12]),'illegal edges')
    for part,colors,w in zip(PARTS,COLORS,[x,y]):
        for j in part:
            row[j-24]=colors[w%4]
            w//=4
        require(not w and Counter(row[j-24] for j in part)==Counter(solved[j] for j in part),
                'illegal centres')
    return bytes(row)


def solve_part(edge,t,part,colors):
    # Independent top-down reconstruction, including all minimizing ties.
    @cache
    def visit(left):
        if not any(left):
            return 0,1
        j=part[12-sum(left)]
        best,count=None,0
        for k,b in enumerate(colors):
            if left[k]:
                rem=list(left)
                rem[k]-=1
                value,n=visit(tuple(rem))
                value+=sum(t[a,b][-1][INDEX[i,j]] for i,a in enumerate(edge,24))
                if best is None or value<best:
                    best,count=value,n
                elif value==best:
                    count+=n
        return best,count
    return visit((3,3,3,3))


def main(depth,keep):
    t=tables(depth)
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        exe=root/'minimum'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'pair_minimum.cpp'),'-o',str(exe)],check=True)
        with (root/'model').open('w') as f:
            prepare(t,f)
        with (root/'model').open() as inp,(root/'out').open('w') as out:
            subprocess.run([str(exe)],stdin=inp,stdout=out,check=True)
        with (root/'out').open() as f:
            rows=sorted((int(v),e,int(g),int(n),int(x),int(y))
                        for e,g,v,n,x,y in map(str.split,f))
    require(len(rows)==len({r[1] for r in rows})==416888 and
            sum(576//r[2] for r in rows)==239500800,'incomplete edge census')
    _,selected=selected_bodies()
    cutoff=min(numerator(b,t) for b in selected)
    denominator=ways(-1,depth)
    report=dict(depth=depth,normal_words=denominator,edge_classes=len(rows),
                selected_minimum=cutoff,global_minimum=rows[0][0],
                edge_classes_beating_selected=sum(r[0]<cutoff for r in rows),
                oriented_bodies_at_minimum=sum(576//g*n for v,e,g,n,x,y in rows if v==rows[0][0]),
                examples=[])
    for v,e,g,n,x,y in rows[:keep]:
        b=decode(e,x,y)
        a,z=[solve_part(b[:12],t,p,c) for p,c in zip(PARTS,COLORS)]
        require(numerator(b,t)==v==a[0]+z[0] and n==a[1]*z[1],'minimum mismatch')
        images={step(c,step(solved[:24]+b,p[24:])) for p,c in group_actions()}
        require(len({b[:12] for b in images})*g==576,'edge orbit')
        report['examples'].append(dict(body=b.hex(),score=v/denominator,numerator=v,
              ties_per_edge=n,edge_stabilizer=g,body_stabilizer=576//len(images),
              selected=bool(images&selected)))
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth',type=int,default=23,choices=(22,23))
    parser.add_argument('--keep',type=int,default=12)
    args=parser.parse_args()
    main(args.depth,args.keep)
