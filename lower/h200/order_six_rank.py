"""Exploratory ranking only. Scores never eliminate a target or imply a distance.

python3 -B order_six_rank.py
"""
from collections import Counter
from math import comb
from statistics import mean,pstdev
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
from model import group_actions,identity,require,step
from order_six import targets,pilot
from pair_walk_order import score
from inverse_six_test import partners,options
from conditional_min import counts,INDEX

HERE=Path(__file__).resolve().parent
PURE=[c for p,c in group_actions() if p==identity]
LABEL={i:next(c for c in PURE if c[i] in (24,36,39)) for i in range(24,44)}
PART={a:0 if a<36 else 1 if a in (36,37,38,41) else 2 for a in range(24,44)}


def conditional(rows,x):
    i=INDEX[x[:24]]
    den=sum(rows[12*i:12*i+12])
    j=[0,0,0]
    v=0
    for a in x[24:]:
        k=PART[a]
        v+=rows[12*(11520*k+INDEX[step(LABEL[a],x[:24])])+j[k]]
        j[k]+=1
    return v/den


def scores(q):
    control=bytes.fromhex(json.loads((HERE/'conditional_min_ties.json').read_text())[0]['state'])
    with TemporaryDirectory(dir=HERE,prefix='order_six_rank_') as tmp:
        exe=Path(tmp)/'counts'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'conditional_min.cpp'),'-o',exe],check=True)
        a,b=[counts(exe,d) for d in (22,23)]
    require(abs(conditional(a,control)-6.597850750980157)<1e-12 and
            abs(conditional(b,control)-6.65220501213592)<1e-12,'control')
    return [(score(x,-1,23),conditional(b,x),conditional(a,x),options(x)) for x in q]


def run():
    q=targets()
    hits=pilot(q)
    links=partners(q)
    data=scores(q)
    print('counts',len(q),len(hits),len(links))
    def kind(i):
        return 'mixed' if i not in links else 'self' if links[i][0]==i else 'paired'
    raw=set(hits)-{394,434,438,439}
    print('pilot sample',Counter(map(kind,range(512))),'raw hits',Counter(map(kind,raw)))
    n=sum(kind(i)=='self' for i in range(512))
    print('null probability of no self hits, assuming exchangeable trials',comb(512-n,len(raw))/comb(512,len(raw)))
    for i in [30,34,1136,26,1,7,430,435]:
        print('case',i,'pilot-miss' if i<512 and i not in hits else 'unpiloted',kind(i),
              'partner',links[i][0] if i in links else None,q[i].hex())
    for name,I in [('all',range(len(q))),('hit',hits),('miss',[i for i in range(512) if i not in hits])]:
        print(name,[(round(mean(col),6),round(pstdev(col),6)) for col in zip(*(data[i][:3] for i in I))])
    rankers={'body23':lambda i:data[i][0],'corner23':lambda i:data[i][1],
             'sum':lambda i:data[i][0]+data[i][1]}
    for name,rank in rankers.items():
        ordered=sorted(range(512),key=rank)
        print('raw hits by quartile',name,[sum(i in raw for i in ordered[j:j+128]) for j in range(0,512,128)])
    for group,pred in [('all',lambda i:True),('mono',lambda i:i in links),('self',lambda i:i in links and links[i][0]==i)]:
        I=[i for i in range(len(q)) if i not in hits and pred(i)]
        print(group,len(I))
        for name,rank in rankers.items():
            print(name,[(i,tuple(round(v,6) for v in data[i])) for i in sorted(I,key=rank)[:6]])


if __name__=='__main__':run()
