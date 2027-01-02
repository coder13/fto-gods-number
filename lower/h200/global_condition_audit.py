"""Recheck full-edge conditional tables and compare rankings at equal pilot budgets."""
import argparse, csv, json, mmap, struct
from collections import defaultdict
from functools import cache
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from statistics import correlation,mean
from global_condition import PARTS,COLORS,HERE
from model import solved,frames,play,undo,require
from neighbor_seeds import canonical,transform_body
from pair_minimum import decode,numerator,tables
from prefix23 import words
from run import parse,ways
from target_ledger import catalogue_bases

R=HERE/'results'
REC=struct.Struct('=97Q')
SITES=sum(PARTS,[])
def edge(b):
    return ''.join(format(x-24,'x') for x in b[:12])


def rec(f,i):
    return REC.unpack_from(f,REC.size*i)


def verify_three(folder,edges):
    expected=defaultdict(lambda:[0]*97)
    for w in words(3):
        for g in frames:
            x=play(g,undo(w))
            z=edge(x[24:])
            if z not in edges:continue
            row=expected[edges[z]]
            row[0]+=1
            for j,i in enumerate(SITES):
                row[1+4*j+COLORS[j//12].index(x[i])]+=1
    with (folder/'d3').open('rb') as f:
        for i in range(len(edges)):
            raw=f.read(REC.size)
            require(raw==REC.pack(*expected[i]) if i in expected else raw==bytes(REC.size),'brute force mismatch')
        require(not f.read(1),'trailing bytes')
    return len(expected)


def score(b,t):
    return sum(t[1+4*j+COLORS[j//12].index(b[i-24])] for j,i in enumerate(SITES))


def opt(t,side):
    @cache
    def dp(rem):
        j=sum(rem)-1
        if j<0:return 0,1
        best=None;ties=0
        for k,n in enumerate(rem):
            if n==0:continue
            r=list(rem)
            r[k]-=1
            v,c=dp(tuple(r))
            v+=t[1+48*side+4*j+k]
            if best is None or v<best:best,ties=v,c
            elif v==best:ties+=c
        return best,ties
    return dp((3,3,3,3))


def ranks(values):
    indexed=sorted(range(len(values)),key=values.__getitem__)
    ans=[0.0]*len(values)
    n=0
    for _,group in groupby(indexed,key=values.__getitem__):
        g=list(group)
        for j in g:ans[j]=n+(len(g)-1)*0.5
        n+=len(g)
    return ans


def trial(f,edges,pilot,d):
    old=tables(d)
    data=[]
    for i,b,y in pilot:
        t=rec(f,edges[edge(b)])
        v=score(b,t)
        data.append((y,numerator(b,old),t[0],v,Fraction(v,t[0]),v-5*t[0]))
    target=ranks([r[0] for r in data])
    n=len(data)//10
    res={}
    for j,name in enumerate(['pair','edges','raw','ratio','linear'],1):
        rank=ranks([r[j] for r in data])
        ix=sorted(range(len(data)),key=lambda i:(rank[i],pilot[i][0]))
        res[name]=dict(spearman=correlation(target,rank),
                       low_decile_mean=mean(data[i][0] for i in ix[:n]),
                       high_decile_mean=mean(data[i][0] for i in ix[-n:]),
                       bottom_decile_overlap=len(set(ix[:n])&set(sorted(range(len(data)),key=lambda i:(target[i],pilot[i][0]))[:n])))
    return dict(n=len(pilot),decile=n,mean=mean(r[0] for r in data),rankings=res)


def run(folder):
    keys=[l.split()[0] for l in (folder/'edges').read_text().splitlines()]
    edges={b:i for i,b in enumerate(keys)}
    require(len(keys)==len(edges)==416888,'edge keys')
    done={l.split()[0] for path in ['global-return-completed.tsv','family-wave/seams-additional.txt']
          for l in (R/path).read_text().splitlines()}
    require(len(done)==3213,'snapshot')
    pilot=[]
    with (R/'pilot24/queue.tsv').open() as source:
        for r in csv.DictReader(source,delimiter='\t'):
            if r['shards22']!='24':continue
            i=int(r['family'])
            b=canonical(play(solved,parse(catalogue_bases()[i]))[24:])[0]
            if sum(transform_body(b,g)==b for g in range(576))!=8:continue
            pilot.append((i,b,int(r['covered22'])))
    require(len({b for i,b,y in pilot})==len(pilot),'pilot duplicate')
    report={'brute_depth3_edge_keys':verify_three(folder,edges),'layers':[]}
    for n,line in enumerate((folder/'layers').read_text().splitlines()):
        d,paths,hi=map(int,line.split())
        require(n==d and 12*ways(-1,d)==paths and 0<hi<2**64,'mass')
        report['layers'].append([n,paths,hi])
    require(len(report['layers'])==24,'layer count')
    for d in (22,23):
        with (folder/f'd{d}').open('rb') as file, mmap.mmap(file.fileno(),0,access=mmap.ACCESS_READ) as f:
            require(len(f)==len(keys)*REC.size,'size')
            mins=[tuple(map(int,r.split()))+(i,) for i,r in enumerate((folder/f'min{d}').read_text().splitlines())]
            require(len(mins)==len(keys),'minima')
            results={}
            for name,key in [('raw',lambda t:t[0]),('linear',lambda t:t[0]-5*t[1])]:
                best=sorted(mins,key=key)
                examples=[]
                for v,m,ties,x,y,i in best[:16]:
                    t=rec(f,i)
                    b=decode(keys[i],x,y)
                    require(t[0]==m and score(b,t)==v,'score')
                    a,c=opt(t,0);z,h=opt(t,1)
                    require(v==a+z and ties==c*h,'independent optimum')
                    k=canonical(b)[0]
                    require(score(k,t)==v and edge(k)==keys[i],'symmetry')
                    examples.append(dict(edge_index=i,body=k.hex(),mass=m,incidences=v,ties=ties,
                                         already_complete=k.hex() in done,
                                         stabilizer=sum(transform_body(k,g)==k for g in range(576))))
                results[name]=dict(best_edge_minima=examples,minimum=key(best[0]),
                                   tied_edge_classes=sum(key(r)==key(best[0]) for r in mins))
            if d==22:results['pilot']=trial(f,edges,pilot,d)
            report[d]=results
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    print(json.dumps(run(p.parse_args().folder),indent=2))
