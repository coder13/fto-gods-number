"""Compare one table per body (0), multi-body tags (1), and C3 (2).
Run python3 -B lower/h200/six_mixed_batch.py --depth 7 --buckets 32.
Timings include table and filter construction, transformations, matching,
and native hit recovery. Shared model and shell setup and Python replay
are outside the kernel. Only the depth-five control uses an archived hint.
"""
import argparse
from array import array
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from six_mixed_probe import HERE,model,action,group_actions,rotations,key,play,solved,step,pose,rename,undo,inv,require,fmt,audit
from six_mixed_groups import partition,perm,mul,ID,targets,combined,opportunities,defaultdict
from six_lifts import images
from model import identity,frames
from pair_walk_order import score

def prioritize(q,done,batch_id=None):
    bins=defaultdict(list)
    for i,x in enumerate(q):
        if (batch_id is not None or i not in done) and opportunities(x)>1:
            bins[x[24:36],partition(x[36:])].append(i)
    full=[v for v in bins.values() if len(v)==18]
    require(bool(full),'no open triple')
    # Queue order is ascending pair-walk score. Average percentile
    # balances all three variants. No inference of a distance follows.
    full.sort(key=sum,reverse=True)
    if batch_id is not None:
        full=[v for v in full if batch_id in v]
        require(len(full)==1,'batch ID is not in an 18-row triple')
    for v in full[:3]:
        print('candidate',v,'scores',[round(score(q[i],-1,23),5) for i in v[::6]],flush=True)
    return full[0]

def rows(q,ids,p=identity,c=identity):
    out={i:step(c,step(q[i],p)) for i in ids}
    return out

def write_group(f,batch,cs):
    idx={v:i for i,v in enumerate(cs)}
    a=next(iter(batch.values()))[36:]
    step1=next(perm(a,x[36:]) for x in batch.values() if x[36:]!=a)
    powers=[ID,step1,mul(step1,step1)]
    require(mul(step1,powers[2])==ID,'wrong order')
    array('I',[len(batch)]).tofile(f)
    for i,t in sorted(batch.items(),key=lambda v:powers.index(perm(a,v[1][36:]))):
        array('I',[i,powers.index(perm(a,t[36:]))]).tofile(f)
        f.write(t)
        look=pose(t[:24])
        array('H',(idx[b''.join(look[x[j:j+4]] for j in range(0,24,4))] for x in cs)).tofile(f)

def run(q,done,d,n,skip=0,batch_id=None,capture=False,prune=False):
    ids=prioritize(q,done,batch_id)
    if batch_id is None:require(not set(ids)&done.keys(),'stale targets')
    pivot=6287
    t=q[pivot]
    lifted=sorted(images(t))[6]
    p,c=next((p,c) for p,c in group_actions() if step(c,step(t,p))==lifted)
    control=rows(q,range(6280,6292),p,c)
    test=rows(q,ids)
    e=key(play(solved,done[pivot][:8]))[24:36]
    with TemporaryDirectory(dir=HERE,prefix='six_mixed_batch_') as name:
        tmp=Path(name)
        exe=tmp/'batch'
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',HERE/'six_mixed_batch.cpp','-o',exe],check=True)
        edges,cs=model(tmp)
        with (tmp/'model').open('ab') as f:
            f.write(b''.join(rotations))
            f.write(b''.join(action(a,b) for a,b in group_actions()))
            array('I',[[x for x,_ in edges].index(e)]).tofile(f)
            write_group(f,control,cs)
            write_group(f,test,cs)
        proc=subprocess.run([exe,str(d),str(n),str(skip),*(['--prune'] if prune else [])],cwd=tmp,check=True,stdout=subprocess.PIPE if capture else None,text=True)
        raw=(tmp/'mixed-hits').read_text().splitlines()
    records=[]
    for line in raw:
        i,k,l,g,left,right=map(int,line.split())
        require((k,l)==((8,9 if d==8 else 8) if i in control else (d+3,d+3+(d==8))),'split')
        def unpack(v,k):
            require(0<=v<(12<<(4*k)),'word token')
            return rotations[v>>(4*k)],[(v>>(4*j))&15 for j in reversed(range(k))]
        r,w=unpack(left,k)
        s,z=unpack(right,l)
        a,b=group_actions()[g]
        x=control[i] if i in control else test[i]
        require(step(b,step(play(step(x,r),w),a))==play(step(solved,s),z),'middle mismatch')
        word=rename(inv(r),w+rename(inv(a),undo(z)))
        require(play(x,word) in frames,'route replay')
        if i in control:word=rename(inv(p),word)
        records.append(f'{i}\t{q[i].hex()}\t{fmt(word)}')
    hits=audit(q,records)
    require(pivot in hits,'failed control')
    print('verified',[(i,fmt(w)) for i,w in hits.items()])
    if capture:return raw,proc.stdout,records

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--depth',type=int,choices=(6,7),default=7)
    ap.add_argument('--buckets',type=int,choices=range(1,129),default=32)
    ap.add_argument('--sample23',action='store_true',help='Run a single 11+12 C3 pass instead of the benchmark')
    ap.add_argument('--skip',type=int,default=0,help='Skip this many ranked buckets in sample mode')
    ap.add_argument('--batch-id',type=int,help='Select a fixed 18-row triple by ID, including already solved cases')
    ap.add_argument('--prune',action='store_true',help='order commuting extensions on the real sample only')
    args=ap.parse_args()
    require(not args.prune or args.sample23,'pruning requires --sample23')
    require(0<=args.skip<416888 and (not args.skip or args.sample23),'skip range or mode')
    q=targets()
    run(q,combined(q),8 if args.sample23 else args.depth,args.buckets,args.skip,args.batch_id,prune=args.prune)
