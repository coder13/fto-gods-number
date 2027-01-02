"""Bridge two sets of projected endpoints using a shared 3+4 join."""
from model import play,identity,moves,allow,undo,frames
from global_checker_rectangle_data import A
from collections import defaultdict,Counter
from time import perf_counter
from pathlib import Path
import gzip,sys,json
p=Path('results/global-reverse3/dense15')
def project(x):return x[24:36]+x[45:51]+x[54:]
def weight(w):return sum(m%8 in A for m in w)
def table(x):return x+bytes(256-len(x))
def raw(w):return bytes(int(m,16) for m in w)
def hx(w):return ''.join(format(m,'x') for m in w)
t=perf_counter()
heads=defaultdict(set);tails=defaultdict(set);old=set()
for x,w in map(str.split,gzip.open(p/'recover6722/verified.tsv.gz','rt')):
    x=bytes.fromhex(x);v=raw(w)
    u=project(play(x,v[:8]));z=project(play(x,v[:-8]))
    heads[u].add(v[:8]);tails[z].add((play(x,v),v[-8:]))
    old.add((u,z,v[8:-8]))
root=project(x)
assert len(heads)==809 and len(tails)==18
def paths(n):
    def rec(w,perm):
        if len(w)==n:
            yield w,project(perm)
            return
        for m in range(16):
            if not w or allow[16*w[-1]+m]:
                yield from rec(w+bytes([m]),moves[m].translate(table(perm)))
    yield from rec(b'',identity)
def expand(k):
    return table(bytes(24)+k[:12]+bytes(9)+k[12:18]+bytes(3)+k[18:])
arm=next((s for s in ('--high','--blind','--distinct','--all') if s in sys.argv),None)
if arm:
    from hashlib import blake2b
    pool=defaultdict(list)
    tr=expand(root)
    for w,perm in paths(5):
        pool[perm.translate(tr)].append(w)
    ends=[(bytes(undo(w)),perm) for w,perm in paths(3)]
    totals=Counter()
    for u,hs in heads.items():
        options=[]
        tr=expand(u)
        for v,perm in ends:
            for w in pool.get(perm.translate(tr),()):
                if allow[w[-1]*16+v[0]] and w+v not in hs:
                    options.append(w+v)
        totals['possible']+=len(options)
        def order(w):
            return (-weight(w) if arm!='--blind' else 0,blake2b(w,digest_size=8).digest())
        chosen=[]
        def action(w):
            perm=play(identity,w)
            return perm[:24]+perm[36:45]+perm[51:54]
        used={action(h) for h in hs} if arm=='--distinct' else set()
        for opt in sorted(options,key=order):
            if arm=='--distinct':
                tag=action(opt)
                if tag in used:
                    totals['skipped']+=1
                    continue
                used.add(tag)
            chosen.append(opt)
            if len(chosen)==12 and arm!='--all':break
        for w in chosen[:12]:
            assert project(play(x,w))==u
        heads[u]=set(chosen)
        totals['retained']+=len(chosen)
        totals['occupied']+=bool(chosen)
        totals['weight']+=sum(map(weight,chosen))
    del pool
    print(json.dumps(dict(arm=arm,heads=totals)),flush=True)
a=perf_counter()
right=defaultdict(list)
for n in range(5):
    suffix=[(bytes(undo(w)),perm) for w,perm in paths(n)]
    for z in tails:
        tr=expand(z)
        for v,perm in suffix:right[perm.translate(tr)].append((z,v))
expand_end='--expand' in sys.argv
if expand_end:
    frame,={f for ts in tails.values() for f,_ in ts}
    by_key=defaultdict(list)
    for v,perm in paths(4):
        by_key[perm.translate(table(frame))].append(v)
    for z in tails:
        tr=expand(z)
        for n in range(5):
            for w,perm in paths(n):
                for v in by_key.get(perm.translate(tr),()):
                    if not w or allow[16*v[-1]+(w[-1]^8)]:
                        tails[z].add((frame,w+bytes(undo(v))))
    print(json.dumps(dict(tails=sum(map(len,tails.values())))),flush=True)
b=perf_counter()
left=list(paths(3))
def bridges(u):
    tr=expand(u)
    for w,perm in left:
        for z,v in right.get(perm.translate(tr),()):
            if not v or allow[w[-1]*16+v[0]]:yield z,w+v
stats=Counter()
for u,hs in heads.items():
    ha=Counter(map(weight,hs))
    for z,v in bridges(u):
        stats['bridges']+=1
        stats['products']+=len(hs)*len(tails[z])
        n=weight(v)
        eligible=sum(h for k,h in ha.items() if k+n>3)*sum(weight(w)+n>3 for _,w in tails[z])
        stats['screen']+=eligible
        stats['usable']+=bool(eligible)
        stats['archived']+=int((u,z,v) in old)
print(json.dumps(dict(stats=stats,setup=a-t,reverse=b-a,join=perf_counter()-b)),flush=True)
if len(sys.argv)<4:sys.exit()
import struct,subprocess
from extend23 import check
from array import array
d,out,exe=map(Path,sys.argv[1:4])
def pack(*v):return struct.pack('<'+'i'*len(v),*v)
t2=perf_counter()
rows=array('I',(int(l.split()[0]) for l in (d/'stream/exact.tsv').read_text().splitlines()))
corners=[bytes(map(int,l.split())) for l in (d/'eight-g/combined-corners.in').read_text().splitlines()[16:11536]]
assert len(rows)==369600 and len(corners)==11520 and sys.byteorder=='little'
buf=bytearray(rows.tobytes()+b''.join(corners)+(d/'eight-g/offsets.u32').read_bytes()+(d/'eight-g/missing.u16').read_bytes()+pack(len(heads),8)+b''.join(moves))
groups=[]
pre={(f,w):play(f,undo(w)) for ts in tails.values() for f,w in ts}
for u,hs in heads.items():
    jobs={}
    for z,v in bridges(u):
        for frame,tail in tails[z]:
            suffix=v+tail
            y=pre[frame,tail]
            for m in reversed(v):y=moves[m^8].translate(table(y))
            assert project(y)==u
            if y not in jobs or (len(suffix),suffix)<(len(jobs[y]),jobs[y]):jobs[y]=suffix
    group=sorted(jobs.items());alts=sorted(hs)
    groups.append((group,alts))
    buf.extend(pack(len(group),len(alts)))
    for y,s in group:
        # All heads have length 8. Force inclusion of both pure and mixed.
        flags=(256<<8) if weight(s)>3 else 0
        buf.extend(y+pack(8,8,1,flags+max(0,4-weight(s[:-8]))))
    for h in alts:buf.append(8);buf.extend(h)
t3=perf_counter()
r=subprocess.run([exe],input=buf,capture_output=True,check=True)
t4=perf_counter()
hits={};skipped=set()
with (d/'eight-g/union.bin').open('rb') as f:
    rank={k:i for i,k in enumerate(rows)}
    cr={c:i for i,c in enumerate(corners)}
    for l in r.stdout.splitlines():
        g,h,j,keep=map(int,l.split())
        group,alts=groups[g]
        y,s=group[j];h=alts[h]
        x=play(y,undo(h));w=h+s
        assert project(x)==root and keep==(min(weight(w[:-8]),weight(w[8:]))>=4)
        check(x,w)
        k=int(''.join(str(A.index(x[i]-36)) for i in (*range(36,45),51,52,53)),4)
        c=cr[x[:24]];f.seek(rank[k]*1440+c//8)
        assert not (f.read(1)[0]>>(c%8)&1)
        if not keep:skipped.add(x)
        if x not in hits or (len(w),w)<(len(hits[x]),hits[x]):hits[x]=w
t5=perf_counter()
seen=set()
for name in ['union.tsv','eight.tsv','both8/both.tsv']:
    seen.update(bytes.fromhex(l.split()[0]) for l in (p/'projected-refill'/name).read_text().splitlines())
if arm:
    seen.update(bytes.fromhex(l.split()[0]) for l in (p/'projected-refill/middle/more.tsv').read_text().splitlines())
prior=len(hits.keys()&seen)
for name in ('bank','draw','free','paired','repair','reverse'):
    with (d/f'b-{name}/verified.tsv').open() as f:
        for l in f:
            x=bytes.fromhex(l.split()[0])
            if x in hits:seen.add(x)
delta=hits.keys()-seen
out.write_text(''.join(x.hex()+'\t'+hx(hits[x])+'\n' for x in sorted(delta)))
print(json.dumps(dict(cuts=sum(len(j) for j,h in groups),prepare=t3-t2,scan=t4-t3,replay=t5-t4,dedup=perf_counter()-t5,products=r.stderr.decode().strip(),gross=len(hits),prior=prior,rejected=len(skipped),delta=len(delta),bodies=len({x[24:] for x in delta}))))
