"""Check edge/centre projection filters against independent normal joins and archived data."""
import argparse, json, subprocess, struct
from collections import Counter
from itertools import combinations
from pathlib import Path
from global_condition_audit import SITES,COLORS,PARTS,REC,edge,R
from model import play,frames,undo,require
from run import parse
from global_gaps import answers
from neighbor_seeds import canonical

TRIPLES=list(combinations(range(12),3))
INDEX={v:i for i,v in enumerate(TRIPLES)}
SIZE=31408133379194880000000


def tags(b):
    for s in range(2):
        for k,a in enumerate(COLORS[s]):
            t=tuple(i for i,j in enumerate(PARTS[s]) if b[j-24]==a)
            yield 220*s+INDEX[t],1<<k


def check_join(folder,edges,indices):
    # The independent join uses ordinary prefix and suffix enumeration.
    # Both solves and replays are in the original, unquotiented edge frame.
    tracked=[3,7,8,9,10,11]
    layers={d:open(folder/f't{d}','rb') for d in tracked}
    results=[]
    with open(folder/'d12','rb') as d12:
        for depth,keys in [(9,indices),(12,indices[:2])]:
            cmd=[folder/'family_wave_join',folder/'model_full',str(depth),'6','2']
            seq=iter(keys)
            with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
                proc.stdin.write(''.join(edges[i]+'\n' for i in keys));proc.stdin.close()
                for line in proc.stdout:
                    name,*parts=line.split()
                    if name=='index':continue
                    if name=='begin':
                        i=next(seq);require(edges[i]==parts[0],'query')
                        want={d:bytearray(440) for d in tracked if d<=depth}
                        total=[0]*97
                        by_length=Counter()
                    elif name=='hit':
                        f,w=parts
                        w=parse(w)
                        x=play(frames[int(f)],undo(w))
                        require(edge(x[24:])==edges[i],'join replay')
                        n=len(w);by_length[n]+=1
                        if n==12:
                            total[0]+=1
                            for j,slot in enumerate(SITES):
                                total[1+4*j+COLORS[j//12].index(x[slot])]+=1
                        elif n<=max(want):
                            for pos,bit in tags(x[24:]):
                                for d,t in want.items():
                                    if n<=d:t[pos]|=bit
                    elif name=='done':
                        require(sum(by_length.values())==int(parts[2]),'join count')
                        for d,a in want.items():
                            layers[d].seek(i*440)
                            require(a==layers[d].read(440),'projection mismatch')
                        if depth==12:
                            d12.seek(i*REC.size)
                            require(REC.pack(*total)==d12.read(REC.size),'length-12 mismatch')
                        results.append(dict(index=i,depth=depth,by_length=dict(sorted(by_length.items()))))
                    else:raise ValueError('join output')
                require(proc.wait()==0 and next(seq,None) is None,'short join')
    for f in layers.values():f.close()
    require(len(results)==len(indices)+2,'missing join')
    return results


def control(folder,ids):
    checks={}
    bank=answers([R/'global-splice-answers.tsv'])
    for d in (7,8,9,10,11):
        passed=set()
        with open(folder/f't{d}','rb') as file:
            for x,w in bank.items():
                b=canonical(play(x,w[:-d])[24:])[0]
                if b in passed:continue
                file.seek(ids[edge(b)]*440)
                row=file.read(440)
                require(all(row[i]&bit for i,bit in tags(b)),'lost suffix')
                passed.add(b)
        checks[d]=len(passed)
    return dict(solutions=len(bank),distinct_suffix_families=checks)


def run(folder):
    data=[line.split() for line in (folder/'edges').read_text().splitlines()]
    edges=[k for k,h in data]
    ids={e:i for i,e in enumerate(edges)}
    require(len(ids)==len(data)==416888,'edge input')
    counts={}
    # Direct count of surviving positions, independent of family orbit sizes.
    # Charge all 11,520 corner completions and divide by 12 goal orientations.
    for line in (folder/'counts').read_text().splitlines():
        d,seen,total,free=map(int,line.split())
        n=0
        with (folder/f't{d}.counts').open('rb') as f:
            for (key,h),(v,) in zip(data,struct.iter_unpack('=Q',f.read()),strict=True):
                n+=(576//int(h))*v
        require(n*960==total,'weighted count')
        edge_only=seen*369600**2*960
        require(0<total<=edge_only<=SIZE,'inclusion')
        counts[d]=dict(edge_only=edge_only,positions_passing=total,pass_rate=total/SIZE,
                       extra_reduction=edge_only/total,passing_families_free_edge_only=free)
    require(set(counts)=={3,7,8,9,10,11},'depths')
    return dict(universe=SIZE,layers=counts,joins=check_join(folder,edges,[274517,264704,0,1,1728,413724,196183]),
                archived=control(folder,ids))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    print(json.dumps(run(p.parse_args().folder),indent=2))
