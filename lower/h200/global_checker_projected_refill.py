"""Replace early solution moves while fixing edges and the inactive palette."""
from model import identity,play,allow,moves,undo,solved
from extend23 import check
from global_checker_rectangle_membership import sites
from global_checker_rectangle_data import A,B
from collections import defaultdict,Counter
from pathlib import Path
from time import perf_counter
import gzip,sys,mmap,json
allframes="--all-frames" in sys.argv
reverse="--solved-end" in sys.argv
join="--join" in sys.argv
screen="--screen" in sys.argv
depth=int(sys.argv[3])
assert not allframes or (reverse and join and depth<=9)
assert depth in (5,6) or (join and (depth in (7,8) or (8<=depth<=10 and reverse)))

t=perf_counter()
d=Path(sys.argv[1])
out=Path(sys.argv[2])
src=Path('results/global-reverse3/dense15/recover6722/verified.tsv.gz')
active=[i for i in range(36,60) if i not in sites]
def project(x):return x[24:36]+bytes(x[i] for i in sites)
def table(x):return x+bytes(256-len(x))
def raw(s):return bytes(int(m,16) for m in s)
seeds={bytes.fromhex(x):raw(s) for x,s in map(str.split,gzip.open(src,'rt'))}
root=next(iter(seeds))
goal=project(root)
assert len(seeds)==6722 and all(project(x)==goal for x in seeds)
if '--from-end' in sys.argv:
    assert not reverse and '--native' in sys.argv
    inputs={}
    for line in Path(sys.argv[sys.argv.index('--from-end')+1]).read_text().splitlines():
        z,v,x,i=line.split()
        z,v,x,i=bytes.fromhex(z),raw(v),bytes.fromhex(x),int(i)
        assert z not in inputs and z not in seeds and project(z)==goal
        assert v[:i]==seeds[x][:i] and i>=8
        check(z,v)
        inputs[z]=v
    seeds=inputs
export='--save-end' in sys.argv
if export:
    assert reverse
    intermediates={}
wanted=defaultdict(list)
for x,w in seeds.items():
    if reverse:
        y=play(x,w)
        wanted[project(y)].append((x,w,y))
        continue
    y=x
    for i in range(depth+1):
        wanted[project(y)].append((x,i,y,min(depth,23-len(w)+i)))
        y=moves[w[i]].translate(table(y))
a=perf_counter()
matches=defaultdict(list)
nodes=0
def visit(x,w):
    global nodes
    nodes+=1
    k=project(x)
    if k in wanted:matches[k].append(w)
    if len(w)==depth:return
    tr=table(x)
    for m in range(16):
        if not w or allow[16*w[-1]+m]:visit(moves[m].translate(tr),w+bytes([m]))
if reverse:
    # Pull the frame back through the fixed head of the solving sequence.
    # For each actual frame require the same projected state at the cut.
    groups=wanted
    wanted=defaultdict(list)
    for group in groups.values():
        for x,w,y in group:
            u=bytes(undo(w[-depth:]))
            wanted[project(play(y,u))].append((x,len(w)-depth,y,depth))
    frames=set(y for group in groups.values() for x,w,y in group)
    assert len(frames)==1
    fixed={x:play(identity,undo(w[:-depth])) for x,w in seeds.items()}
    frame=next(iter(frames))
if join:
    # Index all first halves. For length > split the left part
    # must have exactly split moves, so each spelling occurs once.
    split=max(4,depth-5) if reverse else min(5,depth-2)
    from operator import itemgetter
    gather=itemgetter(*range(24,36),*sites)
    halves=defaultdict(list)
    from model import frames as goals
    def prefix(x,w):
        global nodes
        nodes+=1
        k=bytes(gather(x))
        if k in wanted:matches[k].append((j,w) if allframes else w)
        if len(w)==split:
            halves[k].append((j,w))
            return
        tr=table(x)
        for m in range(16):
            if not w or allow[16*w[-1]+m]:
                prefix(moves[m].translate(tr),w+bytes([m]))
    for j,start in enumerate(goals if allframes else [frame if reverse else root]):prefix(start,b'')
    suffixes=[]
    def suffix(v,p):
        if v:suffixes.append((v,bytes(gather(p))))
        if len(v)<depth-split:
            for m in range(16):
                if not v or allow[16*m+v[0]]:
                    suffix(bytes([m])+v,moves[m^8].translate(table(p)))
    suffix(b'',identity)
    for k,requests in wanted.items():
        y=table(play(frame,undo(seeds[requests[0][0]][-depth:])) if reverse else requests[0][2])
        for v,perm in suffixes:
            nodes+=1
            for j,u in halves.get(perm.translate(y),()):
                if allow[16*u[-1]+v[0]]:matches[k].append((j,u+v) if allframes else u+v)
    del halves
else:visit(frame if reverse else root,b'')
b=perf_counter()
corners={bytes(map(int,l.split())):i for i,l in enumerate((d/'eight-g/combined-corners.in').read_text().splitlines()[16:11536])}
rows={int(l.split()[0]):i for i,l in enumerate((d/'stream/exact.tsv').read_text().splitlines())}
assert len(rows)==369600 and len(corners)==11520
f=(d/'eight-g/union.bin').open('rb')
mask=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
assert len(mask)==369600*1440
sparse='--sparse' in sys.argv
if sparse:
    from array import array
    from bisect import bisect_left
    assert sys.byteorder=='little'
    offsets=array('I',(d/'eight-g/offsets.u32').read_bytes())
    holes=array('H',(d/'eight-g/missing.u16').read_bytes())
    assert len(offsets)==369601 and offsets[-1]==len(holes)==7766426
def covered(x):
    n=0
    for i in active:n=n*4+A.index(x[i]-36)
    c=corners[x[:24]]
    r=rows[n]
    if sparse:
        stop=offsets[r+1]
        j=bisect_left(holes,c,offsets[r],stop)
        if j==stop or holes[j]!=c:return True
        assert not (mask[r*1440+c//8]>>(c%8)&1)
        return False
    return mask[r*1440+c//8]>>(c%8)&1
assert all(covered(x) for x in seeds)
c=perf_counter()
def weight(w):return sum(m%8 in A for m in w)
# Heuristic only: do not classify discarded starts as covered.
assert not screen or (not reverse and depth<=8)
if '--native' in sys.argv:
    import subprocess,struct
    assert sparse and not reverse and depth in (7,8)
    def pack(*xs):return struct.pack('<'+'i'*len(xs),*xs)
    groups=[]
    buf=bytearray(array('I',rows).tobytes()+b''.join(corners)+offsets.tobytes()+holes.tobytes()+pack(len(wanted),depth)+b"".join(moves))
    for k,jobs in wanted.items():
        jobs=[job for job in jobs if job[1]==depth or job[3]==depth]
        alts=sorted(set(matches[k])) if jobs else []
        groups.append((jobs,alts))
        buf.extend(pack(len(jobs),len(alts)))
        for x,i,y,limit in jobs:
            w=seeds[x]
            assert len(w)-i>=8
            flags=sum(256<<j for j in range(depth+1) if weight(w[i+8-j:])>=4)
            buf.extend(y+pack(i,limit,weight(w[:i]),flags+max(0,4-weight(w[i:-8]))))
        for v in alts:
            buf.append(len(v));buf.extend(v)
    ready=perf_counter()
    result=subprocess.run([sys.argv[sys.argv.index('--native')+1]],input=buf,capture_output=True,check=True)
    done=perf_counter()
    fresh={};passing=set();rejected=set()
    for line in result.stdout.splitlines():
        g,h,l,keep=map(int,line.split())
        jobs,alts=groups[g];x,i,y,limit=jobs[l];alt=alts[h]
        v=alt+seeds[x][i:]
        assert keep==(min(weight(v[8:]),weight(v[:-8]))>=4)
        z=play(y,undo(alt))
        assert project(z)==goal and not covered(z)
        check(z,v)
        (passing if keep else rejected).add(z)
        fresh[z]=(v,x,i,len(alt))
    def hx(w):return ''.join(format(m,'x') for m in w)
    out.write_text(''.join(f'{z.hex()}\t{hx(v)}\t{x.hex()}\t{i}\t{j}\n' for z,(v,x,i,j) in sorted(fresh.items())))
    print(json.dumps(dict(depth=depth,passing=len(passing),rejected=len(rejected),lost=len(rejected-passing),union=len(fresh),native=result.stderr.decode().strip(),setup=c-t,serialize=ready-c,process=done-ready,verify=perf_counter()-done)))
    sys.exit()
fresh={};seen=set();counts=Counter()
for k,jobs in wanted.items():
    assert matches[k]
    if screen:
        buckets=defaultdict(list)
        for x,i,y,limit in jobs:
            tail=seeds[x][i:-8]
            assert len(seeds[x])-i>=8
            for price in range(0 if i==depth else depth,limit+1):
                if weight(seeds[x][i+8-price:])>3:
                    buckets[price,4-weight(tail)].append((x,i,y,limit))
        available={}
    for alt in sorted(set(matches[k])):
        if allframes:j,alt=alt
        selected=jobs
        if screen:
            key=(len(alt),weight(alt))
            if key not in available:
                available[key]=[job for (price,need),group in buckets.items() if price==key[0] and need<=key[1] for job in group]
            selected=available[key]
            if not selected:continue
        p=table(play(goals[j] if allframes else frame,alt)) if reverse else play(identity,undo(alt))
        for x,i,y,limit in selected:
            if len(alt)>limit:continue
            if reverse:

                counts['products']+=1
                v=seeds[x][:i]+bytes(undo(alt))
                z=fixed[x].translate(p)
                if export and z not in seeds:
                    candidate=(len(v),v,x,i)
                    if z not in intermediates or candidate<intermediates[z]:
                        intermediates[z]=candidate
                if z in seeds or z in seen:continue
                seen.add(z)
                assert project(z)==goal
                if not covered(z):
                    check(z,v)
                    fresh[z]=(v,x,i,len(alt))
                continue
            if depth>=6 and (max(i,len(alt))<depth or not any(m%8 in A for m in alt+seeds[x][:i])):continue
            counts['products']+=1
            z=p.translate(table(y))
            if z in seeds or z in seen:continue
            seen.add(z)
            assert project(z)==goal
            if not covered(z):
                v=alt+seeds[x][i:]
                check(z,v)
                fresh[z]=(v,x,i,len(alt))
                counts['mixed' if any(m%8 in A for m in alt+seeds[x][:i]) else 'B']+=1
e=perf_counter()
def hx(w):return ''.join(format(m,'x') for m in w)
out.write_text(''.join(f'{z.hex()}\t{hx(v)}\t{x.hex()}\t{i}\t{j}\n' for z,(v,x,i,j) in sorted(fresh.items())))
print(json.dumps(dict(allframes=allframes,sparse=sparse,screen=screen,join=join,reverse=reverse,depth=depth,seeds=len(seeds),keys=len(wanted),nodes=nodes,additional=len(seen),fresh=len(fresh),bodies=len({x[24:] for x in fresh}),counts=counts,setup=a-t,index=b-a,mask=c-b,query=e-c)))

if export:
    Path(sys.argv[sys.argv.index('--save-end')+1]).write_text(''.join(
        f'{z.hex()}\t{hx(v)}\t{x.hex()}\t{i}\n'
        for z,(_,v,x,i) in sorted(intermediates.items())))
