"""Transport unsolved detector rows to shared requests. Verify successes in both models."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from audit_rows import corners
from extend23 import check,inverse,rename
from model import group_actions,moves,play,rotations,solved,step,require,frames,tables
from family_wave_reach import R,HERE,ROOT
from positive import convert,stickers32
from run import fmt,parse


def physical(x):
    out=bytearray(72)
    f=convert.native.index
    for i in range(24):
        out[9*f(solved[i])+i//8]=f(x[i])
    for i in range(36,60):
        out[9*f(solved[i]-36)+6+i%3]=f(x[i]-36)
    for slot,((i,j),faces) in enumerate(zip(convert.edges,convert.facepairs)):
        for face in faces:
            c,=[q for q in convert.facepairs[x[24+slot]-24] if (q in stickers32.A)==(face in stickers32.A)]
            out[9*face+3+(3-i//2-j//2)]=c
    require(convert.project(out)==x,'physical start')
    for p in stickers32.frames():
        y=step(out,p)
        if convert.project(y)[:4]==solved[:4]:
            r=next(r for r in rotations if step(x,r)==convert.project(y))
            return ''.join(map(str,y)),r
    raise ValueError('corner frame')


def solve(exe,tables,query,budget,ms,threads):
    pairs=[physical(x) for x in query]
    t=perf_counter()
    p=subprocess.run([exe,tables,str(threads),str(ms)],text=True,check=True,
                     input=''.join(raw+'\n' for raw,_ in pairs),stdout=subprocess.PIPE)
    elapsed=perf_counter()-t
    start,*rows=p.stdout.splitlines()
    require(start=='ready' and len(rows)==len(pairs),'helper')
    out={}
    for x,(raw,r),line in zip(query,pairs,rows):
        src,w=line.split('\t')
        require(raw==src,'solver order')
        if w:
            v=rename(inverse(r),[convert.move(m) for m in w.split()])
            check(x,v,budget)
            out[x]=v
    return out,elapsed


def queries(file,d):
    cs=sorted(corners())
    row,=[r.split() for r in file.read_text().splitlines() if r.startswith(f'pivot\t{d}\t')]
    return [cs[int(i)]+bytes.fromhex(row[2]) for i in row[10:]]


def prepare(w):
    subprocess.run(['c++','-O3','-std=c++17',HERE/'family_wave_shared.cpp',
                    '-o',w/'share'],check=True)
    tables()
    with (w/'model').open('wb') as f:
        for r in (solved,*moves,*frames,*sorted(corners())):
            f.write(r)
        for p,c in group_actions():f.write(p+c)


def snapshot(second):
    def rows(kind):
        return gzip.decompress((R/('shared-'+kind+'.tsv.gz')).read_bytes()).decode().splitlines()
    gaps,completed=rows('gaps'),rows('completed')
    if second:
        # Freeze the later census by recording the indices removed from
        # the original gap file. Do not feed these indices into training.
        removed=set(map(int,(R/'shared-removed.txt').read_text().split()))
        require(len(removed)==726 and removed<=set(range(len(gaps))),'changed census')
        for i in removed:
            b,h,*_=gaps[i].split()
            completed.append(b+'\t'+h+'\tderived')
        completed.sort()
        gaps=[x for i,x in enumerate(gaps) if i not in removed]
    return gaps,completed


def schedule(w,second):
    gaps,completed=snapshot(second)
    (w/'complete').write_text('\n'.join(completed)+'\n')
    tasks={}
    with (w/'split').open('w') as f:
        for line in gaps:
            b,h,n,*ids=line.split()
            split=sha256(bytes.fromhex(b)).digest()[0]&1
            print(b,h,n,split,*ids,file=f)
            tasks[b]=(split,list(map(int,ids)))
    require(len(tasks)==(663 if second else 1389),'census drift')
    out=subprocess.check_output([w/'share','complete','split'],cwd=w)
    (w/'plan').write_bytes(out)
    return tasks


def routes(w,d):
    return {b:[tuple(map(int,f.split(','))) for f in path]
            for tag,depth,b,*path in map(str.split,(w/'plan').read_text().splitlines())
            if tag=='route' and int(depth)==d}


def lift(tasks,links,answers,d):
    cs=sorted(corners())
    acts=group_actions()
    if not answers:return {},set()
    root,={x[24:] for x in answers}
    expanded={}
    for x,v in answers.items():
        check(x,v,23-d)
        for p,c in acts:
            y=step(c,step(x,p))
            if y[24:]==root:
                u=rename(p,v)
                check(y,u,23-d)
                expanded.setdefault(y,u)
    result={}
    done=set()
    for b,path in links.items():
        split,indices=tasks[b]
        require(split==1 and 0<len(path)<=d,'partition')
        complete=True
        for i in indices:
            x=cs[i]+bytes.fromhex(b)
            y=x
            for m,g in path:
                p,c=acts[g]
                y=step(c,step(step(y,moves[m]),p))
            require(y[24:]==root,'misdirected path')
            if y not in expanded:
                complete=False
                continue
            v=expanded[y]
            for m,g in reversed(path):
                v=[m]+rename(inverse(acts[g][0]),v)
            check(x,v,23)
            result[x]=v
        if complete:done.add(b)
    return result,done


def historical(w):
    start=perf_counter()
    tasks=schedule(w,False)
    selected=queries(w/'plan',3)
    links=routes(w,3)
    require(len(selected)==22 and len(links)==360,'historical scope')
    answers={}
    counts=[]
    for label in ['bank','extra']:
        old=len(answers)
        for kind,h,s in map(str.split,(R/'shared-evidence.tsv').read_text().splitlines()):
            if kind!=label:continue
            x=bytes.fromhex(h)
            if x in selected:
                require(x not in answers,'duplicate')
                answers[x]=parse(s)
        counts.append(len(answers)-old)
    require(counts==[13,9],'source split')
    hits,done=lift(tasks,links,answers,3)
    now={r.split()[0] for r in snapshot(True)[1]}
    require(len(hits)==22980 and len(done)==360 and done<=now,'replay')
    print('historical verification seconds',perf_counter()-start,file=sys.stderr)
    return dict(shared=len(selected),bank=counts[0],external=counts[1],held_out=len(done),
                replayed=len(hits),new=len(done-now),sha256=sha256(b''.join(
                    x+bytes(v)+b'\xff' for x,v in sorted(hits.items()))).hexdigest())


def trial(w,d,options):
    start=perf_counter()
    tasks=schedule(w,True)
    cs=sorted(corners())
    links=routes(w,2 if not d else d)
    control=routes(w,2)
    require(links.keys()==control.keys() and len(links)==5,'different testing cases')
    direct={cs[i]+bytes.fromhex(b) for b in links for i in tasks[b][1]}
    requests=queries(w/'plan',d) if d else sorted(direct)
    info=dict(families=sorted(links),requests=[x.hex() for x in requests])
    if not options.helpers:return info
    require(options.ms>=len(requests),'per-request time must be positive')
    exe=options.helpers/('cpu'+str(23-d))
    ready=perf_counter()
    supplied,elapsed=solve(exe,options.tables,requests,23-d,options.ms//len(requests),2)
    if d:
        hits,done=lift(tasks,links,supplied,d)
    else:
        hits=supplied
        done={b for b in links if all(cs[i]+bytes.fromhex(b) in hits for i in tasks[b][1])}
    require(set(hits)<=direct,'unexpected result')
    total=perf_counter()-start
    info.update(setup=ready-start,solver=elapsed,verification=total-elapsed-(ready-start),
                seconds=total,solutions={x.hex():fmt(v) for x,v in sorted(hits.items())},
                completed=sorted(done),per_hour=3600*len(done)/total)
    return info


def controls(folder,table_path):
    from audit_rows import physical_maps,physical_play
    from random import Random
    rng=Random(5346)
    for _ in range(100):
        path=[rng.randrange(16) for _ in range(25)]
        x=play(solved,path)
        raw,r=physical(x)
        y=physical_play(stickers32.SOLVED,path,physical_maps())
        require(any(bytes(map(int,raw))==step(y,p) for p in stickers32.frames()),'geometry')
    for d in (21,22,23):
        x=play(solved,[0,2,4,9])
        hits,_=solve(folder/f'cpu{d}',table_path,[x],d,1000,2)
        require(x in hits,'solver control')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--helpers',type=Path,help='directory of cpu21, cpu22 and cpu23')
    p.add_argument('--tables',type=Path,default=ROOT/'data/upper/local-tables')
    p.add_argument('--ms',type=int,default=30000)
    p.add_argument('--controls',action='store_true',help='only validate the CPU helpers and frame conversions')
    args=p.parse_args()
    if args.controls:
        if not args.helpers:p.error('--controls requires --helpers')
        controls(args.helpers,args.tables)
        return
    with TemporaryDirectory() as folder:
        w=Path(folder)
        prepare(w)
        results={'historical':historical(w)}
        for d in (2,0,1):
            results[d]=trial(w,d,args)
        saved=json.loads((R/'shared-benchmark.json').read_text())
        require(saved['historical']==results['historical'],'changed historical replay')
        for d in (0,1,2):
            for field in ('families','requests'):
                require(saved[str(d)][field]==results[d][field],'changed evaluation set')
        print(json.dumps(results,indent=2))


if __name__=='__main__':
    main()
