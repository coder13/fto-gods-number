"""Compare complete named lifts and replay the resulting positive witnesses."""
import argparse
from collections import Counter
from gzip import compress
from hashlib import sha256
from itertools import permutations, product
import json
import os
from pathlib import Path
from random import Random
import subprocess
from time import perf_counter

from extend23 import check, inverse, rename
from family_wave_rewrite import certificate
from model import ROOT, allow, frames, moves, play, require, rotations, solved, step, undo
from run import ways, parse, fmt
from twist_packed import ALPHABETS, model

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE/'results/global-template-hits.tsv'
LABELS = bytes(sum(ALPHABETS, ()))
NAMES = [bytes(a+b) for a,b in product(*(permutations(c) for c in ALPHABETS))]
RANK = {v:i for i,v in enumerate(NAMES)}
TABLE = [bytes.maketrans(LABELS, s) for s in NAMES]
DATA = solved + b''.join(moves+frames) + allow
SEED = 20261231
MASS = sum(ways(-1,d) for d in range(10))


def sample(rng, n, shorter=False):
    rank = rng.randrange(MASS if shorter else ways(-1,n))
    if shorter:
        for n in range(10):
            if rank < ways(-1,n):
                break
            rank -= ways(-1,n)
    out = []
    for r in reversed(range(n)):
        for m in range(16):
            if out and not allow[16*out[-1]+m]:
                continue
            if rank < ways(m,r):
                out.append(m)
                break
            rank -= ways(m,r)
    require(rank==0 and len(out)==n,'unrank')
    return out


def propose(n,seed=SEED):
    rng = Random(seed)
    for _ in range(n):
        p = sample(rng,14)
        s = sample(rng,9,True)
        f = rng.randrange(12)
        mid = play(frames[f],undo(s)).translate(rng.choice(TABLE))
        root = play(mid,undo(p))
        yield (f'{root[24:].hex()}\t{fmt(p)}\t{mid[24:].hex()}\t9\t-1\n', fmt(s), f)


def decode(path):
    rows=[]
    for line in path.read_text().splitlines():
        i,s,f,x,ok=line.split()
        rows.append((int(i),s,int(f),bytes.fromhex(x),int(ok)))
    return sorted(rows)


def audit(queries,rows,archive=False):
    start=perf_counter()
    forward,reverse,first={},{},set()
    raw,raw_first=set(),set()
    groups=Counter()
    original=boundaries=0
    lengths={}
    output=[]
    require(len(set(rows))==len(rows),'duplicate row')
    for i,s,f,x,ok in rows:
        require(0<=i<len(queries) and 0<=f<12,'index')
        b,p,mid,r,d=queries[i].split()
        root=bytes.fromhex(b)
        front,tail=parse(p),parse(s)
        w=front+tail
        require(len(tail)<=int(r) and all(allow[16*a+b] for a,b in zip(tail,tail[1:])),'suffix')
        require(ok==(1 if not front or not tail else allow[16*front[-1]+tail[0]]),'boundary')
        require(check(x,w)==frames[f],'forward')
        # One representative site per colour determines both permutations.
        k=RANK[bytes(x[24+root.index(c)] for c in LABELS)]
        require(root.translate(TABLE[k])==x[24:] and
                bytes.fromhex(mid).translate(TABLE[k])==play(x,front)[24:],'naming')
        u=play(solved,w)
        t=inverse(rotations[f])
        y,v=step(u,t),rename(t,undo(w))
        require(check(y,v)==step(solved,t),'inverse')
        if x not in forward:
            first.add(y)
            raw_first.add(u)
        forward.setdefault(x,w)
        reverse.setdefault(y,v)
        raw.add(u)
        lengths[i]=min(lengths.get(i,24),len(tail))
        groups[i]+=1
        original+=k==0
        boundaries+=ok
        if archive:
            output.append(f'{i}\t{s}\t{f}\t{x.hex()}\t{ok}\t{k}\t{y.hex()}\t{fmt(v)}\n')
    require(len(groups)==len(queries),'missing query')
    for i,line in enumerate(queries):
        d=int(line.split()[-1])
        require(d==-1 or d==lengths[i],'distance')
    shortest=[x for i,s,f,x,ok in rows if len(parse(s))==lengths[i]]
    stats=dict(queries=len(queries), paths=len(rows), forward=len(forward),
               bodies=len({x[24:] for x in forward}), original_paths=original,
               boundary_normal=boundaries, shortest_paths=len(shortest),
               shortest_forward=len(set(shortest)), inverse=len(reverse),
               inverse_lost=len(reverse)-len(first), raw_inverse=len(raw),
               raw_inverse_lost=len(raw)-len(raw_first),
               multiplicities=dict(sorted(Counter(groups.values()).items())),
               replay_s=round(perf_counter()-start,5))
    return stats,forward,reverse,''.join(output).encode()


def kernel(folder,forward,reverse):
    src="""import Fto.Sliced
namespace Fto.Examples.FamilyWaveNames
open Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
"""
    names=['forward','reverse']
    for name,group in zip(names,[forward,reverse]):
        src+=certificate(name,group,23)
    src+='end Fto.Examples.FamilyWaveNames\n'
    (folder/'Names.lean').write_text(src)
    env=dict(os.environ)
    env.setdefault('LEAN_PATH',str(ROOT/'lean/.lake/build/lib/lean'))
    run=subprocess.run(['lean','-j1','--stdin'],cwd=ROOT/'lean',env=env,
                       input=src,text=True,capture_output=True)
    msg=run.stdout+run.stderr
    expected=' '.join(f"'Fto.Examples.FamilyWaveNames.{k}_solved' depends on axioms: "
                      "[propext, Classical.choice, Quot.sound]" for k in names)
    require(run.returncode==0 and ' '.join(msg.split())==expected,msg[:1500])
    return sha256(src.encode()).hexdigest()



def report(folder, n):
    from family_wave_join import projection
    folder.mkdir(parents=True)
    stats = dict(seed=SEED,archive_sha256=sha256(ARCHIVE.read_bytes()).hexdigest())
    def timed(tag,cmd,env=None):
        t=perf_counter()
        lines=subprocess.check_output(cmd,cwd=folder,input=DATA,env=env).decode().splitlines()
        stats[tag]=dict(seconds=round(perf_counter()-t,5),log=lines)
        print(tag,*lines,sep='\n',flush=True)
        return lines

    t=perf_counter()
    for exe,src in [('names','family_wave_names'),('lift','family_wave_lift'),
                    ('routes','family_wave_routes'),('index','global_template')]:
        subprocess.run(['c++','-O3','-march=native','-std=c++17','-pthread',
                        HERE/(src+'.cpp'),'-o',folder/exe],check=True)
    stats['compile_s']=round(perf_counter()-t,5)
    t=perf_counter()
    model(folder)
    (folder/'physical').write_bytes(projection())
    (folder/'model-input').write_bytes(DATA)
    stats['shared_model_s']=round(perf_counter()-t,5)
    timed('radius_eight',['./index','8'])
    proposals=list(propose(n))
    # Include every cap and a miss at cap zero, an empty prefix, different
    # solved frames and nonidentity colourings. These are separate controls.
    controls=[]
    for d in range(10):
        p=parse(proposals[d][1])[:d]
        body=play(frames[d],undo(p)).translate(TABLE[575-d])[24:].hex()
        controls.append(f'{body}\t-\t{body}\t{d}\t-1\n')
    miss=play(solved,[1])[24:].hex()
    controls.append(f'{miss}\t-\t{miss}\t0\t-1\n')
    archive=ARCHIVE.read_text().splitlines(True)
    def put(tag,lines):
        (folder/tag).write_text(''.join(lines))
    put('sample',archive+controls+[p[0] for p in proposals])
    timed('trial',['./lift','sample','base','down'])
    all_rows=decode(folder/'down')
    require(decode(folder/'base')==all_rows,'plain vs mask')
    offset=len(archive)+len(controls)
    original=[row for row in all_rows if row[0]<len(archive)]
    require(not any(r[0]==offset-1 for r in all_rows),'zero-radius miss')
    # A path and a frame uniquely determine the unlabelled middle.
    # Draw uniformly in that product. Thin each group by its multiplicity.
    m=Counter(i-offset for i,*_ in all_rows if i>=offset)
    found={(i-offset,s,f) for i,s,f,x,ok in all_rows if i>=offset}
    require(all((j,s,f) in found for j,(_,s,f) in enumerate(proposals)),'seed recovery')
    rng=Random(SEED+1)
    accepted=[i for i in range(n) if rng.randrange(m[i])==0]
    require(accepted,'empty sample')
    fresh=[proposals[i][0] for i in accepted]
    put('fresh',fresh)
    # Independent reference on every archived query, shallow controls, and
    # the first 64 fresh proposals, including paths later thinned away.
    put('ref',archive+controls+[p[0] for p in proposals[:64]])
    for split in [4,5]:
        timed(f'join{split}',['./names','ref',str(split),'ref.out'])
        require(decode(folder/'ref.out')==[r for r in all_rows if r[0]<offset+64],'MITM')
    timed('conditional',['./lift','fresh','fresh.base','fresh.down'],dict(os.environ,FTO_REPEAT_LIFT='1'))
    target=decode(folder/'fresh.down')
    remap={j:i for i,j in enumerate(accepted)}
    require(target==decode(folder/'fresh.base')==
            [(remap[j-offset],*row) for j,*row in all_rows if j-offset in remap],'conditional')
    env=dict(os.environ,FTO_REFERENCE_REPLAY='1')
    logs=timed('direct',['./routes','physical']+
               [v for i in range(3) for v in ('fresh',f'fresh.direct{i}')]+
               ['sample','sample.direct'],env)
    require(all_rows==decode(folder/'sample.direct'),'direct lift')
    for i in range(3):
        require(target==decode(folder/f'fresh.direct{i}'),'direct conditional')
    num=sum(int(line.split()[3]) for line in logs if line.startswith('depth '))
    stats['route_index_bytes']=8*num+2*(416888+1)*4
    require(f"resident_bytes {stats['route_index_bytes']} " in '\n'.join(logs),'index size')
    stats['proposals']=n
    stats['accepted_sha256']=sha256((folder/'fresh').read_bytes()).hexdigest()
    stats['fresh']=audit(fresh,target)[0]
    stats['archive'],a,b,g=audit(archive,original,True)
    stats['witness_sha256']=sha256(g).hexdigest()
    (folder/'names.tsv.gz').write_bytes(compress(g,mtime=0))
    stats['lean_sha256']=kernel(folder,a,b)
    (folder/'names.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats['archive'],stats['fresh'],flush=True)


def replay(directory):
    import gzip
    stats=json.loads((directory/'names.json').read_text())
    g=gzip.decompress((directory/'names.tsv.gz').read_bytes())
    require(sha256(g).hexdigest()==stats['witness_sha256'] and
            sha256(ARCHIVE.read_bytes()).hexdigest()==stats['archive_sha256'],'receipt')
    rows=[]
    for line in g.decode().splitlines():
        i,s,f,x,ok,k,y,v=line.split()
        rows.append((int(i),s,int(f),bytes.fromhex(x),int(ok)))
    stats2,a,b,h=audit(ARCHIVE.read_text().splitlines(),rows,True)
    require(h==g and all(stats['archive'][k]==v for k,v in stats2.items()
            if k not in ('multiplicities','replay_s')),'archive')
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        require(kernel(Path(d),a,b)==stats['lean_sha256'],'Lean file')
    print(stats2)


def radix(folder):
    subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread','-DFAMILY_RADIX',
                    HERE/'family_wave_routes.cpp','-o',folder/'radix'],check=True)
    inputs=[folder/'stream'/f'batch{i}' for i in range(8)]
    inputs.append(folder/'sample')
    t=perf_counter()
    log=subprocess.check_output(['./radix','physical',
            *(v for p in inputs for v in (p,p.with_suffix('.radix')))],cwd=folder,input=DATA,
            env=dict(os.environ,FTO_REFERENCE_REPLAY='1')).decode().splitlines()
    stats=dict(seconds=round(perf_counter()-t,5),log=log)
    for p in inputs:
        require(decode(p.with_suffix('.direct'))==decode(p.with_suffix('.radix')),'radix')
    print(*log,sep='\n')
    (folder/'radix.json').write_text(json.dumps(stats,indent=2)+'\n')


def confirm(folder):
    stats={}
    files=[folder/'stream'/f'batch{i}' for i in reversed(range(8))]
    for tag,exe,arg in [('radix','./radix','physical'),('direct','./routes','physical'),
                        ('masked','./lift','--stream')]:
        t=perf_counter()
        log=subprocess.check_output([exe,arg,*(v for p in files for v in
                (p,p.with_suffix('.repeat')))],cwd=folder,input=DATA,
                env=dict(os.environ,FTO_REFERENCE_REPLAY='1')).decode().splitlines()
        stats[tag]=dict(seconds=round(perf_counter()-t,5),log=log)
        for p in files:
            require(decode(p.with_suffix('.masked'))==decode(p.with_suffix('.repeat')),'repeat')
        print(tag,*log[-8:],sep='\n',flush=True)
    (folder/'confirm.json').write_text(json.dumps(stats,indent=2)+'\n')


def stream(folder):
    """Disjoint inputs after the main build. Never reuse an earlier query."""
    work=folder/'stream'
    work.mkdir()
    stats={}
    def run(tag,*args):
        t=perf_counter()
        log=subprocess.check_output(args,cwd=folder,input=DATA,
                  env=dict(os.environ,FTO_REFERENCE_REPLAY='1')).decode().splitlines()
        print(tag,*log,sep='\n',flush=True)
        stats[tag]=dict(seconds=round(perf_counter()-t,5),log=log)
    proposals=list(propose(65536,SEED+2))
    (work/'proposal').write_text(''.join(s for s,_,_ in proposals))
    run('draw','./lift','--stream','stream/proposal','stream/answers')
    rows=decode(work/'answers')
    m=Counter(i for i,*_ in rows)
    found={(i,s,f) for i,s,f,x,ok in rows}
    require(all((j,s,f) in found for j,(_,s,f) in enumerate(proposals)),'seed recovery')
    rng=Random(SEED+3)
    lines=[s for i,(s,_,_) in enumerate(proposals) if rng.randrange(m[i])==0]
    old=set((folder/'sample').read_text().splitlines(True))
    require(len(lines)==len(set(lines)) and not old.intersection(lines),'disjoint')
    stats['queries']=len(lines)
    stats['input_sha256']=sha256(''.join(lines).encode()).hexdigest()
    files=[]
    for i in range(8):
        p=work/f'batch{i}'
        p.write_text(''.join(lines[i::8]))
        files.append(p)
    for tag,exe,arg in [('masked','./lift','--stream'),('direct','./routes','physical')]:
        run(tag,exe,arg,*(v for p in files for v in (p,p.with_suffix('.'+tag))))
    total=0
    for p in files:
        x=decode(p.with_suffix('.direct'))
        require(x==decode(p.with_suffix('.masked')),'stream mismatch')
        total+=len(x)
    stats['solutions']=total
    (folder/'stream.json').write_text(json.dumps(stats,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--replay',action='store_true')
    g.add_argument('--stream',action='store_true')
    g.add_argument('--radix',action='store_true')
    g.add_argument('--confirm',action='store_true')
    p.add_argument('--count',type=int,default=8192)
    args=p.parse_args()
    if args.replay:
        replay(args.directory)
    elif args.stream:
        stream(args.directory.resolve())
    elif args.radix:
        radix(args.directory.resolve())
    elif args.confirm:
        confirm(args.directory.resolve())
    else:
        require(args.count>=64,'need 64 reference cases')
        report(args.directory.resolve(),args.count)
