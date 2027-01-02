"""Offline, corner-specific scheduling experiment for archived opening searches."""
from collections import defaultdict
import json
from pathlib import Path
from random import Random
import re
from statistics import mean
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from model import (allow, corner_tree, frames, group_actions, identity, moves,
                   play, require, solved, stabilizer, step)
from pair_walk_order import score, TAILS
from prefix23 import words
from run import parse, ways
from symmetric import orbit
from target_ledger import catalogue_bases

HERE=Path(__file__).resolve().parent
ROWS=sorted(corner_tree())
INDEX={r:i for i,r in enumerate(ROWS)}


def query(binary,depth,queries):
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'queries'
        with path.open('w') as f:
            actions=[c for p,c in group_actions() if p==identity]
            require(len(actions)==12 and all({step(c,x) for x in frames}==set(frames)
                    for c in actions),'frame relabellings')
            for v in [*moves,*actions,*frames,allow,*ROWS,orbit(24),orbit(36),orbit(45)]:
                print(*v,file=f)
            print(depth,file=f)
            for m,b,ids in queries:
                print(m,len(ids),*b,*ids,file=f)
        with path.open() as f:
            out=subprocess.check_output([binary],stdin=f,text=True)
        result=[tuple(map(float,line.split())) for line in out.splitlines()]
        require(len(result)==len(queries),'missing return')
        return result


def brute(binary):
    checks=[]
    actual=[]
    for w in ([0,1],[0,2,1],[4,6,5],[1,12,11,14]):
        x=play(solved,w)
        for last in (0,3,7,10):
            checks.append((last,x[24:],[INDEX[x[:24]]]))
            a=b=c=0
            for p in words(3):
                if not allow[16*last+p[0]]:continue
                y=play(x,p)
                for g in frames:
                    if y[:24]==g[:24]:
                        a+=1
                        b+=sum(y[i]==g[i] for i in range(24,36))
                        c+=sum(y[i]==g[i] for i in range(36,60))
            actual.append((a,b,c))
    require(query(binary,3,checks)==actual,'corner walk disagrees with unrestricted projection')
    require(any(a>0 for a,b,c in actual),'empty test')


def data(archive,depth):
    groups=defaultdict(dict)
    with tarfile.open(HERE/'results/runpod-a40'/archive) as tf:
        for entry in tf:
            match=re.search(rf'axis(\d+)\.{depth}/(\d+)\.json$',entry.name)
            if not match: continue
            i,j=map(int,match.groups())
            rec=json.load(tf.extractfile(entry))['body']
            require(j not in groups[i] and rec['begin'][:2]==[j,j+1],'expected one opening')
            groups[i][j]=rec['hits'].keys()
    return groups


def experiment(binary,depth,archives):
    # For each random order, use only the positions still outstanding
    # when one supplied orbit remains. The set may omit unsolved rows.
    queries=[]
    trials=[]
    lookup={}
    for archive in archives:
        for i,records in sorted(data(archive,depth).items()):
            base=catalogue_bases()[i]
            actions,first=stabilizer(base)
            root=play(solved,parse(base))
            orbits={}
            for x in ROWS:
                if x not in orbits:
                    orbit_ids=tuple(sorted({step(c,step(x,p[:24])) for p,c in actions}))
                    for r in orbit_ids: orbits[r]=orbit_ids
            hits={j:{orbits[bytes.fromhex(key)] for key in keys} for j,keys in records.items()}
            supplied=set().union(*hits.values())
            for trial in range(32):
                ids=sorted(records)
                Random(i+10000*trial).shuffle(ids)
                unseen=supplied.copy()
                for k,j in enumerate(ids):
                    if len(unseen)<=1: break
                    unseen.difference_update(hits[j])
                if len(unseen)!=1: continue
                left=unseen.pop()
                cases=[]
                for j in ids[k:]:
                    if (i,left,j) not in lookup:
                        a,b=divmod(j,len(TAILS))
                        w=(first[a],)+TAILS[b]
                        state=play(root,w)
                        dest=[INDEX[play(r+root[24:],w)[:24]] for r in left]
                        lookup[i,left,j]=(len(queries),ways(w[-1],depth-15),
                                          score(state,w[-1],depth-4))
                        queries.append((w[-1],state[24:],dest))
                    cases.append((left in hits[j],*lookup[i,left,j]))
                trials.append((i,left,cases))
    results=query(binary,depth-4,queries)
    stats=defaultdict(list)
    seen=defaultdict(set)
    for i,left,cases in trials:
        ranks=[]
        for hit,idx,den,pair in cases:
            c,e,z=results[idx]
            require(c>0,'zero corner count')
            # A uniform edge permutation matches one edge on average.
            # Each centre has four possible colours, hence six matches.
            ranks.append((hit,den,[pair,c/ways(queries[idx][0],depth-4),e/c,z/c,pair+e/c+z/c]))
        def work(order):
            cost=0
            for j in order:
                cost+=ranks[j][1]
                if ranks[j][0]: return cost
            raise ValueError('missing supplied word')
        hitcount=sum(r[0] for r in ranks)
        baseline=sum(d/(hitcount if h else hitcount+1) for h,d,_ in ranks)
        metrics=[work(sorted(range(len(ranks)),key=lambda j:-ranks[j][2][m]))/baseline for m in range(5)]
        stats[i].append(metrics)
        seen[i].add(left)
    require(stats,'no matching trials')
    print('depth',depth,'family trials distinct_last_orbits pair corners edges centres combined')
    families=[]
    for i,rows in stats.items():
        averages=[mean(x) for x in zip(*rows)]
        families.append(averages)
        print(i,len(rows),len(seen[i]),*[round(x,4) for x in averages])
    print('family means',*[round(mean(x),4) for x in zip(*families)])


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        binary=Path(tmp)/'corner_walk'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'corner_walk.cpp'),'-o',str(binary)],check=True)
        brute(binary)
        experiment(binary,22,['hist1112-depth22.tar.gz','batch1-search.tar.gz'])
        experiment(binary,23,['target-prefix-1176-1157.tar.gz','depth23.tar.gz'])
