"""Run an unnamed-centre scan. Save every hit for forward and reverse replay.

Receipts record positive evidence only. Shard counters cannot prove a miss.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from extend23 import check
from global_palette import slot_for_hit
from model import allow, play, require, solved, tables, undo
from palette_ledger import PaletteLedger
from run import fmt, ordinal, parse, ways


def validate(plan):
    d,r,k,n,start,end=(plan[key] for key in ('depth','radius','split','shards','start','end'))
    require(all(type(v) is int for v in (d,r,k,n,start,end)) and
            1<=d<=23 and 0<=r<=min(11,d) and 1<=k<=min(6,d)
            and 0<=start<end<=n<=min(10000000,ways(-1,k)), 'scan settings')
    return d,r,k,n,start,end


def pairs(stream,ledger,plan):
    """Consume one ordered stream. Repeated hits must reach the inverse side."""
    depth,_,split,n,start,end=validate(plan)
    size=ways(-1,split)
    require(next(stream,'').strip()=='palette-v1','wrong worker version')
    for i in range(start,end):
        a,b=size*i//n,size*(i+1)//n
        require(next(stream,'').strip()==f'begin {i} {a} {b} {size}','wrong shard')
        count=0
        for line in stream:
            tag,*info=line.split()
            if tag=='done':
                shard,total,*levels=map(int,info)
                require(shard==i and total==count and len(levels)==depth-split and
                        all(x>=0 for x in levels) and (not levels or levels[0]==b-a),
                        'bad counters')
                break
            require(tag=='hit' and len(info)==2,'expected unmerged hit')
            f,w=int(info[0]),parse(info[1])
            require(len(w)<=depth and all(allow[16*j+k] for j,k in zip(w,w[1:])),
                    'solution order or budget')
            require((i==0 if len(w)<split else a<=ordinal(w[:split])<b),'wrong prefix')
            slot=slot_for_hit(ledger,f,w,depth)
            rev=undo(w)
            y=play(solved,w)
            require(check(y,rev,depth)==solved,'reverse replay')
            count+=1
            yield i,f,slot,ledger.state(slot),w,y,rev
        else:
            raise ValueError('truncated shard')
    require(next(stream,None) is None,'trailing output')


def replay(path,expected_body,plan,export=None):
    ledger=PaletteLedger(expected_body)
    count=0
    with Path(path).open() as stream:
        header=json.loads(stream.readline())
        require(header==dict(plan=plan,template=ledger.body(0).hex(),
                             model=sha256(tables()).hexdigest()),'wrong receipt')
        for i,f,slot,x,w,y,rev in pairs(stream,ledger,plan):
            if export is not None:
                print(i,f,slot,x.hex(),fmt(w),y.hex(),fmt(rev),sep='\t',file=export)
            count+=1
    return dict(hits=count,forward_positions=ledger.total,
                assignments=sum(c>0 for c in ledger.counts),reverse_replayed=count)


def scan(exe,body,plan,path,batch=256,fast=False):
    d,r,k,n,start,end=validate(plan)
    require(1<=batch<=2**20 and (fast or r<=6),'batch or filter size')
    template=PaletteLedger(body).body(0)
    with TemporaryDirectory(dir=Path(path).parent) as tmp:
        root=Path(tmp)
        model,base,raw=(root/t for t in ('model','base','receipt'))
        model.write_bytes(tables())
        base.write_bytes(bytes(c-24 for c in template))
        with raw.open('w') as out:
            print(json.dumps(dict(plan=plan,template=template.hex(),
                                  model=sha256(tables()).hexdigest())),file=out,flush=True)
            subprocess.run([Path(exe).resolve(),model,base,*map(str,(d,r,k,n,batch,int(fast)))],
                           input=''.join(f'{i}\n' for i in range(start,end)),text=True,
                           stdout=out,check=True)
        result=replay(raw,body,plan)
        # Publish only after the child exits cleanly and the entire replay passes.
        Path(path).hardlink_to(raw)
        return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipt',type=Path)
    p.add_argument('--engine',type=Path,help='omit to recheck a saved receipt')
    root=p.add_mutually_exclusive_group(required=True)
    root.add_argument('--scramble',help='native hex, - for solved')
    root.add_argument('--body',help='36 bytes in hex, labels as in Data.lean')
    p.add_argument('--depth',required=True,type=int)
    p.add_argument('--radius',required=True,type=int)
    p.add_argument('--split',type=int,default=2)
    p.add_argument('--shards',type=int,default=1)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int)
    p.add_argument('--batch',type=int,default=256)
    p.add_argument('--fast',action='store_true')
    p.add_argument('--export',type=Path,help='paired TSV for downstream consumers')
    a=p.parse_args()
    body=bytes.fromhex(a.body) if a.body is not None else play(solved,parse(a.scramble))[24:]
    plan=dict(depth=a.depth,radius=a.radius,split=a.split,shards=a.shards,
              start=a.start,end=a.shards if a.end is None else a.end)
    if a.engine:
        require(not a.receipt.exists(),'receipt exists')
        result=scan(a.engine,body,plan,a.receipt,a.batch,a.fast)
    if a.export:
        with a.export.open('x') as out:result=replay(a.receipt,body,plan,out)
    elif not a.engine:result=replay(a.receipt,body,plan)
    print(json.dumps(result))
