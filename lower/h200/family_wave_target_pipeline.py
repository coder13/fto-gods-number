"""Measure a bounded producer/consumer on Global Search's target ownership format."""
import argparse
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
from random import Random
from time import perf_counter

from extend23 import check, rename
from global_checker_target_ownership import Canonical, seeds, sample_actions, shard, priority
from global_checker_route import A, B, End
from model import corner_tree, frames, play, require, undo


def plan(archive, n):
    rng=Random(230031)
    seed_rows=list(seeds(archive,n))
    ends={s:End(f) for s,f in [('A',A),('B',B)]}
    blocks=[]
    a,b=A[0],B[0]
    for seed in seed_rows:
        x=bytes.fromhex(seed['state']);w=seed['scramble'];frame=seed['frame']
        for label,side,extra in [('0','A',[]),('1','B',[a]),('2','A',[b]),('3','B',[a,b])]:
            path=w+extra;root=play(frames[frame],path)
            end=ends[side];ids=sample_actions(end,23-len(path),rng)
            from model import identity
            ci={p[:24]:i for i,p in enumerate(end.core)}
            ti={p[24:36]:i for i,p in enumerate(end.trit)}
            for v in [[],[a],[b],[a,b]]:
                if all(m%8 in (A if side=='A' else B) for m in v):
                    p=play(identity,v);ids.add(81*ci[p[:24]]+ti[p[24:36]])
            blocks.append((f'{seed["row"]:04d}-{label}',side,frame,path,root,sorted(ids)))
    return blocks,ends


def generate(archive,n,order,send):
    start=perf_counter()
    blocks,ends=plan(archive,n)
    can=Canonical()
    setup=perf_counter()-start
    send(('setup',setup))
    for j in order:
        start=perf_counter()
        bid,side,frame,path,root,ids=blocks[j]
        end=ends[side];rows=[]
        for i in ids:
            v=end.path(i);y=play(root,v);key,g=can.key(y)
            word=None
            if len(path)+len(v)<=23 and not bid.endswith('-0'):
                word=tuple(rename(can.group[g][0],undo(path+v)))
            rows.append((key,bid,word))
        send(('batch',bid,rows,perf_counter()-start))


def worker(archive,n,order,queue):
    try:
        generate(archive,n,order,queue.put)
    except Exception as e:
        queue.put(('error',repr(e)))
    finally:
        queue.put(('end',))


def masks(records,corner_ids):
    # Same canonical body/corner indexing and bit order as the target-shard format.
    bodies={}
    for key,(_,word) in records.items():
        body=key[24:];c=corner_ids[key[:24]]
        seen,proven=bodies.setdefault(body,(bytearray(1440),bytearray(1440)))
        seen[c//8] |= 1<<(c%8)
        if word is not None:proven[c//8] |= 1<<(c%8)
    h=sha256()
    for body,(seen,proven) in sorted(bodies.items()):
        h.update(body);h.update(seen);h.update(proven)
    return h.hexdigest(),len(bodies)


def trial(archive,n,order,parallel,corner_ids):
    start=perf_counter();records={};verified=set();gains=[];gen=merge=verify=setup=0
    def consume(msg):
        nonlocal gen,merge,verify,setup
        if msg[0]=='setup':setup=msg[1];return
        _,bid,rows,t=msg;gen+=t
        before=sum(w is not None for _,w in records.values())
        t=perf_counter()
        for key,owner,word in rows:
            old_owner,old=records.get(key,(owner,None))
            candidate=(len(word),word,owner) if word is not None else None
            if candidate is not None and (old is None or candidate<old):
                # Verify each retained physical witness once, in both models.
                token=(key,word)
                if token not in verified:
                    v=perf_counter();check(key,word);verify+=perf_counter()-v
                    verified.add(token)
                old=candidate
            records[key]=(min(old_owner,owner),old)
        merge+=perf_counter()-t
        after=sum(w is not None for _,w in records.values())
        gains.append((bid,after-before))
    if parallel:
        ctx=get_context('spawn');q=ctx.Queue(maxsize=2)
        p=ctx.Process(target=worker,args=(archive,n,order,q));p.start()
        try:
            while True:
                msg=q.get(timeout=180)
                if msg[0]=='end':break
                if msg[0]=='error':raise RuntimeError(msg[1])
                consume(msg)
            p.join();require(p.exitcode==0,'producer exit')
        finally:
            if p.is_alive():p.terminate();p.join()
            q.close()
    else:generate(archive,n,order,consume)
    m=perf_counter();mask_sha,bodies=masks(records,corner_ids);mask_s=perf_counter()-m
    wall=perf_counter()-start
    return records,dict(mask_sha256=mask_sha,bodies=bodies,mask_s=mask_s,wall_s=wall,setup_s=setup,generation_s=gen,
                        merge_including_verify_s=merge,verification_s=verify,
                        unique=len(records),proven=sum(w is not None for _,w in records.values()),
                        verified_witnesses=len(verified),increments=gains)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('reference',type=Path)
    p.add_argument('output',type=Path);a=p.parse_args()
    n=len(json.loads(a.reference.read_text())['seeds'])
    require(1<=n<=4,'seed bound')
    t=perf_counter();corner_ids={c:i for i,c in enumerate(sorted(corner_tree()))}
    common_setup=perf_counter()-t
    order=list(range(4*n));order.append(0)
    fast,fr=trial(a.archive,n,order,True,corner_ids)
    slow,sr=trial(a.archive,n,order,False,corner_ids)
    rev,rr=trial(a.archive,n,list(reversed(order)),False,corner_ids)
    require(fast==slow==rev,'order independence')
    require(fr['increments'][-1][1]==sr['increments'][-1][1]==0,'repeat gain')
    require(fr['mask_sha256']==sr['mask_sha256']==rr['mask_sha256'],'mask equality')
    rows=[]
    for key,(owner,w) in sorted(fast.items(),key=lambda x:priority(x[0])):
        rows.append('\t'.join((str(shard(key[24:])),key[24:].hex(),str(corner_ids[key[:24]]),
             owner,'proven' if w else 'unknown',w[2] if w else '-',
             ''.join(format(m,'x') for m in w[1]) if w else '-')))
    digest=sha256(('\n'.join(rows)+'\n').encode()).hexdigest()
    expected=json.loads(a.reference.read_text())['ownership_uncompressed_sha256']
    require(digest==expected,'Global ownership format agreement')
    result=dict(pipeline=fr,serial=sr,reverse=rr,common_corner_setup_s=common_setup,ownership_sha256=digest,
                pipeline_speedup=(common_setup+sr['wall_s'])/(common_setup+fr['wall_s']),repeat_zero=True,
                reverse_equal=True,global_reference_equal=True,
                scope='Finite Global sampled target panel. CPU only. Spawn and full verification included. No global credit.')
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
