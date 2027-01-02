"""Stream Global Search's target-format receipts into exact corner masks."""
import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
from time import perf_counter

from extend23 import check
from global_checker_target_ownership import shard
from model import corner_tree, require

WIDTH=1440


def batches(path):
    with gzip.open(path,'rt') as f:
        bid=None;rows=[]
        for line in f:
            b,body,c,word=line.rstrip('\n').split('\t')
            if bid is not None and b!=bid:
                yield bid,rows;rows=[]
            bid=b;rows.append((bytes.fromhex(body),int(c),word))
        if rows:yield bid,rows


def produce(path,q):
    try:
        for b,rows in batches(path):q.put(('batch',b,rows))
    except Exception as e:q.put(('error',repr(e)))
    finally:q.put(('end',))


def digest(masks):
    h=sha256()
    for body,(seen,proven) in sorted(masks.items()):
        h.update(body);h.update(seen);h.update(proven)
    return h.hexdigest()


def run(path,corners,mode):
    begin=perf_counter();masks={};increments=[];verified=set();verify_s=merge_s=0
    def add(b,rows):
        nonlocal verify_s,merge_s
        new=0
        for body,c,word in rows:
            require(len(body)==36 and 0<=c<11520,'target coordinate')
            x=masks.get(body)
            if x is None:x=masks[body]=(bytearray(WIDTH),bytearray(WIDTH))
            seen,proven=x;byte,bit=divmod(c,8);flag=1<<bit
            seen[byte]|=flag
            if word!='-':
                token=(body,c,word)
                if token not in verified:
                    t=perf_counter();check(corners[c]+body,[int(x,16) for x in word])
                    verify_s+=perf_counter()-t;verified.add(token)
                new+=not bool(proven[byte]&flag);proven[byte]|=flag
        increments.append((b,new))
    def consume(b,rows):
        nonlocal merge_s
        t=perf_counter();v=verify_s;add(b,rows);merge_s+=perf_counter()-t-(verify_s-v)
    if mode=='pipeline':
        ctx=get_context('spawn');q=ctx.Queue(maxsize=2)
        p=ctx.Process(target=produce,args=(path,q));p.start()
        try:
            while True:
                m=q.get(timeout=180)
                if m[0]=='end':break
                if m[0]=='error':raise RuntimeError(m[1])
                consume(m[1],m[2])
            p.join();require(p.exitcode==0,'producer failed')
        finally:
            if p.is_alive():p.terminate();p.join()
            q.close()
    else:
        rows=list(batches(path))
        if mode=='reverse':rows.reverse()
        for b,r in rows:consume(b,r)
    t=perf_counter();out=digest(masks);hash_s=perf_counter()-t
    return dict(wall_s=perf_counter()-begin,merge_s=merge_s,verification_s=verify_s,
                hash_s=hash_s,bodies=len(masks),seen=sum(sum(x.bit_count() for x in a) for a,_ in masks.values()),
                proven=sum(sum(x.bit_count() for x in b) for _,b in masks.values()),
                digest=out,increments=increments),masks


def reference(path):
    with gzip.open(path,'rt') as f:
        for line in f:
            sh,body,c,owner,status,source,word=line.rstrip('\n').split('\t')
            body=bytes.fromhex(body);c=int(c)
            require(int(sh)==shard(body),'shard')
            yield body,c,status=='proven'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sources',type=Path);p.add_argument('ownership',type=Path)
    p.add_argument('output',type=Path);a=p.parse_args()
    t=perf_counter();corners=sorted(corner_tree());setup=perf_counter()-t
    fast,f=run(a.sources,corners,'pipeline')
    serial,s=run(a.sources,corners,'serial')
    reverse,r=run(a.sources,corners,'reverse')
    require(f==s==r,'order independence')
    expected={}
    for body,c,ok in reference(a.ownership):
        if body not in expected:expected[body]=(bytearray(WIDTH),bytearray(WIDTH))
        seen,proven=expected[body];seen[c//8]|=1<<(c%8)
        if ok:proven[c//8]|=1<<(c%8)
    require(f==expected,'Global target masks')
    # Repeat the exact first source and require zero additional proven bits.
    first=next(batches(a.sources));repeat={k:(bytearray(x),bytearray(y)) for k,(x,y) in f.items()}
    for body,c,word in first[1]:
        require(body in repeat and repeat[body][0][c//8]>>(c%8)&1,'repeat seen')
        if word!='-':require(repeat[body][1][c//8]>>(c%8)&1,'repeat proof')
    result=dict(common_corner_setup_s=setup,pipeline=fast,serial=serial,reverse=reverse,
                speedup=(setup+serial['wall_s'])/(setup+fast['wall_s']),
                repeated_source_new_bits=0,reverse_equal=True,global_masks_equal=True,
                scope='Frozen finite target-format receipts. Includes decompression, merge, dual replay and mask hashing; excludes upstream generation and file output. CPU only.')
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
