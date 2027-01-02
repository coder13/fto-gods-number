"""Offline shared suffix accounting for the exact --tight four-turn plans.

Keep all short-hit work. At each four-turn endpoint, group identical bodies
under frame-preserving symmetries. A singleton keeps the usual normal
adjacency. A shared endpoint searches *all* first suffix moves and enforces
normal adjacency only within its suffix. This reset matters because a
transported turn may commute in the opposite order. For a shortest solution
its transported suffix has a normal representative of no greater length,
for the same transported corner. Pull this suffix back through the inverse
turn renaming, prepend the original prefix and close under the original
stabilizer. No negative inference from a positive ledger is valid here.

The metric is the exact number of unfiltered depth-12 forward words
(depth 23, radius 11) before any Bloom rejection. It excludes fixed costs
and is not elapsed GPU time. There is no engine support in this prototype.
"""
import json
from functools import lru_cache
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from check_openings import reduced
from model import (group_actions, identity, moves, play, require, solved,
                   stabilizer, step, tables)
from neighbor_seeds import canonical, transform_body
from orbit_prefix import effect
from prefix23 import words
from run import ways, parse
from symmetric import realize

HERE=Path(__file__).resolve().parent
A=group_actions()
HEADER=b''.join(p+c for p,c in A)


def compile_helper(folder):
    dest=Path(folder)/'prefix_reduce_bin'
    subprocess.run(['c++','-std=c++17','-O3',HERE/'prefix_reduce.cpp','-o',dest],check=True)
    return dest


def canonicalize(exe,rows):
    result=subprocess.run([exe],input=HEADER+b''.join(rows),capture_output=True,check=True)
    require(len(result.stdout)==2*len(rows),'transport count')
    return [a+256*b for a,b in zip(result.stdout[::2],result.stdout[1::2])]


@lru_cache(None)
def patterns(first,ids):
    tail=list(words(3))
    paths=[(m,)+w for m in first for w in tail]
    return [(paths[i],effect(paths[i])[24:]) for i in ids]


def openings(body):
    base=realize(solved[:24]+body)
    require(play(solved,parse(base))[24:]==body,'incorrect root')
    ids=reduced(base)[0]
    return patterns(stabilizer(base)[1],ids)


def endpoints(exe,body):
    plan=openings(body)
    table=solved[:24]+body+bytes(196)
    rows=[perm.translate(table) for w,perm in plan]
    for (w,_),b,g in zip(plan,rows,canonicalize(exe,rows),strict=True):
        yield transform_body(b,g),w,g


def lift(prefix,g,suffix):
    p,_=A[g]
    inv=bytes(p.index(i) for i in identity)
    return tuple(prefix)+tuple(moves.index(step(p,step(moves[m],inv))) for m in suffix)


def count(exe,bodies,depth=12):
    require(depth>4,'insufficient depth')
    reset=ways(-1,depth-4)
    cost=[ways(i,depth-4) for i in range(16)]
    seen={}
    total=single=combined=single_n=original=0
    for body in bodies:
        local={}
        for key,w,g in endpoints(exe,body):
            amount=cost[w[-1]]
            original+=1
            total+=amount
            local[key]=reset if key in local else amount
        single_n+=len(local)
        single+=sum(local.values())
        for key,amount in local.items():
            seen[key]=reset if key in seen else amount
    combined=sum(seen.values())
    return dict(families=len(bodies),openings=(original,single_n,len(seen)),
                work=(total,single,combined),
                saved_pct=[round(100*(total-v)/total,4) for v in (single,combined)])


def ranked():
    rows=(HERE/'results/neighbor-ranked-20261231.tsv').read_text().splitlines()
    return [(bytes.fromhex(b),int(i),11520-int(n)) for b,i,m,n,_ in map(str.split,rows)]


def main():
    tables()
    rows=ranked()
    with TemporaryDirectory(prefix='prefix_reduce') as tmp:
        exe=compile_helper(tmp)
        manifest=HERE/'results/neighbors-20261231/manifest.json'
        completed={bytes.fromhex(c['body']) for c in json.loads(manifest.read_text())['certificates']}
        pending=[b for b,i,k in rows if b not in completed]
        print('pending',sum(k for b,i,k in rows if b not in completed),
              count(exe,pending),flush=True)
        for n in [1,2,3,13]:
            subset=[b for b,i,k in rows if 0<k<=n]
            print('missing 1..',n,'holes',sum(k for b,i,k in rows if 0<k<=n),
                  count(exe,subset),flush=True)
        print('all including seeded',count(exe,[b for b,i,k in rows]),flush=True)
        lines=(HERE/'results/order-six-probe-20261231.log').read_text().splitlines()
        six=[bytes.fromhex(l.split()[2]) for l in lines if l.startswith('candidate ')]
        print('order six',count(exe,six),flush=True)
        siblings=sorted({canonical(step(solved[:24]+six[0],m)[24:])[0] for m in moves})
        print('first order-six candidate neighbours',count(exe,siblings),flush=True)

if __name__=='__main__':
    main()
