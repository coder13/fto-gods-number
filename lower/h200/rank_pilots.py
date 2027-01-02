"""Rank families for depth-first follow-up. No sample can establish a miss.

Inputs are the saved catalogue, audited ledger index, verified physical
screens and pilot receipts. The two fixed-row screens use different local
family numbers. Only the 62 order-12 entries need a numbering offset.
"""
import argparse
from collections import defaultdict
from csv import DictReader
from multiprocessing import Pool
from pathlib import Path

from model import close_corners, play, require, solved
from pilot_rows import load_rows
from run import parse


def analyse(job):
    i,base,root,targets=job
    counts=[]
    covered=set()
    for depth in (22,23):
        folder=root/f'axis{i}.{depth}'
        ids,words=set(),{}
        if (folder/'plan.json').exists():
            ids,words=load_rows(folder,base,depth)
            covered.update(close_corners(base,words))
        counts.extend((len(ids),len(covered)))
    left=[t for t in targets if t[1] not in covered]
    return i,counts,left


def inputs(root):
    cat=(root/'catalogue').read_text().splitlines()
    require(len(cat)==1407,'catalogue')
    bases={i:line.split()[2] for i,line in enumerate(cat,31)}
    with (root/'index.tsv').open() as f:
        done={int(r['family']):r['native_body_hex'] for r in DictReader(f,delimiter='\t')}
    require(set(range(31))<=done.keys(),'axis index')
    for i,body in done.items():
        if i>=31:
            require(play(solved,parse(bases.pop(i)))[24:].hex()==body,'ledger body')
    starts={}
    for name,offset,n in [('starts',0,14388),('starts12',1345,124)]:
        lines=(root/name).read_text().splitlines()
        require(len(lines)==n,'fixed-row count')
        for line in lines:
            raw,i,c=line.split()
            require(raw not in starts,'duplicate fixed row')
            starts[raw]=(int(i)+offset,c)
    lengths={}
    for name in ('solved25.tsv','words12.tsv','shorter.tsv'):
        for line in (root/name).read_text().splitlines():
            raw,text=line.split('\t')
            d=len(text.split())
            require(raw in starts and d<=(23 if name=='shorter.tsv' else 25),'screen')
            lengths[raw]=min(lengths.get(raw,26),d)
    # These labels describe earlier capped attempts, never minimum distances.
    hard={line.split()[0] for line in (root/'miss25').read_text().splitlines()}
    by=defaultdict(list)
    for raw,(i,key) in starts.items():
        length=lengths.get(raw,0)
        if i in bases and (length==0 or length>23):
            by[i].append((raw,key,length,int(raw in hard)))
    return [(i,b,root/'seed',by[i]) for i,b in bases.items()]


def rank(root,dest,workers):
    jobs=inputs(root)
    with Pool(workers) as pool:
        rows=list(pool.imap_unordered(analyse,jobs,chunksize=4))

    def priority(row):
        i,(n,c,m,u),left=row
        # Within a common pilot budget, fewer hits and more fixed
        # survivors warrant a closer look. Never reward missing samples.
        if n<24: return (2,0,0,0,i)
        return (0 if left else 1, -(len(left)+sum(t[3] for t in left)),
                c, -sum(t[2]==24 for t in left),i)

    rows.sort(key=priority)
    dest.mkdir(exist_ok=True,parents=True)
    with (dest/'queue.tsv').open('w') as f,(dest/'targets.tsv').open('w') as g:
        print('family','shards22','covered22','shards23','covered_union',
              'fixed_left','word24','word25','no_word','miss25_left',sep='\t',file=f)
        print('family','stickers','corner','best_supplied_length','miss25',sep='\t',file=g)
        for i,counts,left in rows:
            print(i,*counts,len(left),*(sum(t[2]==d for t in left) for d in (24,25,0)),
                  sum(t[3] for t in left),sep='\t',file=f)
            for raw,key,d,hard in left:
                print(i,raw,key,d or '-',hard,sep='\t',file=g)
    (dest/'jobs').write_text(' '.join(str(i) for i,_,_ in rows)+'\n')
    print('families',len(rows),'sampled22',sum(c[0]>=24 for _,c,_ in rows),
          'sampled23',sum(c[2]>0 for _,c,_ in rows),
          'union',sum(c[3] for _,c,_ in rows),'fixed left',sum(len(t) for _,_,t in rows),
          'with 24-turn words',sum(x[2]==24 for _,_,t in rows for x in t))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--workers',type=int,default=4)
    a=ap.parse_args()
    rank(a.root,a.dest,a.workers)
