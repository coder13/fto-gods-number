"""Run or recheck a shared-table scan. A miss is never an exclusion."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from extend23 import check
from global_palette import slot_for_hit
from global_palette_search import validate
from model import allow, play, require, solved, tables, undo
from palette_ledger import PaletteLedger
from run import fmt, ordinal, parse, ways

# Distinct edge orbits from the earlier serial CPU control.
CONTROL='''010ad96d 880e8196 4308b7a3 41f440d5 6bba0966 11b89619 f0257e71 0e34eb0b
5898582f 5e0602ae ef6d1840 7de0670e 59a708cb 438f4173 95ce0e4d 381919d4'''.split()


def inputs(bodies,plan,widths,batch):
    depth,radius,split,n,start,end=validate(plan)
    require(1<=len(bodies)<=16 and widths and
            all(type(w) is int and 1<=w<=len(bodies) for w in widths),'lane count')
    require(1<=batch<=2**20 and (not radius or depth>split+radius),'worker dimensions')
    keys=[PaletteLedger(b).body(0) for b in bodies]
    require(len(set(keys))==len(keys),'duplicate template')
    roots=b''.join(bytes(v-24 for v in k) for k in keys)
    model=tables()
    return model,roots,dict(templates=[k.hex() for k in keys],plan=plan,widths=widths,
                            batch=batch,model=sha256(model).hexdigest())


def replay(stream,meta,export=None):
    depth,radius,split,n,start,end=validate(meta['plan'])
    ledgers=[PaletteLedger(bytes.fromhex(s)) for s in meta['templates']]
    size=ways(-1,split)
    def expect(text):
        require(next(stream,'').strip()==text,'expected '+text)
    expect(f'wave-v1 {len(ledgers)} {size}')
    records=[]
    reference=None
    for width in meta['widths']:
        expect(f'scan {width} {start} {end}')
        by_shard=Counter()
        totals=[0]*(depth-split)
        for i in range(start,end):
            a,b=size*i//n,size*(i+1)//n
            for first in range(0,len(ledgers),width):
                stop=min(len(ledgers),first+width)
                expect(f'group {i} {first} {stop}')
                group_size=(b-a)*(stop-first)
                expect(f'begin 0 0 {group_size} {group_size}')
                count=0
                for line in stream:
                    tag,*info=line.split()
                    if tag=='done':
                        lane,total,*levels=map(int,info)
                        require(lane==0 and total==count and len(levels)==len(totals)
                                and all(v>=0 for v in levels)
                                and (not levels or levels[0]==group_size),'wrong counters')
                        for j,v in enumerate(levels):totals[j]+=v
                        break
                    require(tag=='hit' and len(info)==3,'raw hit required')
                    lane,f=int(info[0]),int(info[1])
                    require(first<=lane<stop,'wrong lane')
                    w=parse(info[2])
                    require(len(w)<=depth and fmt(w)==info[2] and
                            all(allow[16*j+k] for j,k in zip(w,w[1:])),'path')
                    require(i==0 if len(w)<split else a<=ordinal(w[:split])<b,'wrong shard')
                    hit=i,lane,f,info[2]
                    if reference is None:
                        slot=slot_for_hit(ledgers[lane],f,w,depth)
                        y=play(solved,w)
                        require(check(y,undo(w),depth)==solved,'inverse replay')
                        if export is not None:
                            print(i,lane,f,slot,ledgers[lane].state(slot).hex(),info[2],
                                  y.hex(),fmt(undo(w)),sep='\t',file=export)
                    by_shard[hit]+=1
                    count+=1
                else:raise ValueError('incomplete group')
        tag,k,calls,seconds=next(stream,'').split()
        require(tag=='finish' and int(k)==width and int(calls)>=0 and
                isfinite(float(seconds)) and float(seconds)>=0,'bad finish')
        if reference is None:reference=by_shard,totals
        require(reference==(by_shard,totals),'batch changed hits or levels')
        records.append(dict(width=width,calls=int(calls),seconds=float(seconds)))
    require(next(stream,None) is None,'trailing data')
    hits,levels=reference
    normalized=Counter({(lane,f,w):v for (i,lane,f,w),v in hits.items()})
    require(sum(normalized.values())==sum(hits.values()),'ambiguous prefix')
    return dict(hits=sum(hits.values()),unique_by_template=[l.total for l in ledgers],
                hit_sha256=sha256(repr(sorted(normalized.items())).encode()).hexdigest(),
                levels=levels,runs=records)


def scan(path,exe,bodies,plan,widths,batch,fast=True,raw=False):
    model,roots,meta=inputs(bodies,plan,widths,batch)
    d,r,k,n,start,end=validate(plan)
    require(fast or r<=6,'need indexed edges')
    if exe:
        require(not raw,'cannot generate headerless receipts')
        with TemporaryDirectory(dir=path.parent) as tmp:
            root=Path(tmp)
            (root/'model').write_bytes(model)
            (root/'roots').write_bytes(roots)
            receipt=root/'receipt'
            with receipt.open('x') as out:
                print(json.dumps(meta,sort_keys=True),file=out,flush=True)
                subprocess.run([Path(exe).resolve(),root/'model',root/'roots',
                    *map(str,(len(bodies),d,r,k,n,batch,int(fast)))],
                    input=''.join(f'{w} {start} {end}\n' for w in widths),
                    stdout=out,text=True,check=True)
            result=scan(receipt,None,bodies,plan,widths,batch,fast)
            path.hardlink_to(receipt)
            return result
    with path.open() as f:
        if not raw:require(json.loads(f.readline())==meta,'header mismatch')
        result=replay(f,meta)
    return dict(meta=meta,**result)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipt',type=Path)
    p.add_argument('--engine',type=Path)
    p.add_argument('--raw',action='store_true',help='replay headerless pilot log')
    p.add_argument('--slow',action='store_true',help='unindexed keys for tiny controls')
    p.add_argument('--depth',type=int,default=11)
    p.add_argument('--radius',type=int,default=6)
    p.add_argument('--split',type=int,default=2)
    p.add_argument('--shards',type=int,default=17)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int)
    p.add_argument('--batch',type=int,default=8192)
    p.add_argument('--widths',type=int,nargs='+',default=[1,4,16,16,4,1])
    g=p.add_mutually_exclusive_group()
    g.add_argument('--scrambles',nargs='+')
    g.add_argument('--bodies',nargs='+')
    a=p.parse_args()
    bodies=([bytes.fromhex(s) for s in a.bodies] if a.bodies else
            [play(solved,parse(s))[24:] for s in a.scrambles or CONTROL])
    plan=dict(depth=a.depth,radius=a.radius,split=a.split,shards=a.shards,
              start=a.start,end=a.shards if a.end is None else a.end)
    print(json.dumps(scan(a.receipt,a.engine,bodies,plan,a.widths,a.batch,
                          not a.slow,a.raw),indent=2))


if __name__=='__main__':main()
