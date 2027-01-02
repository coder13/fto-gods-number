"""Shared suffix search and separate positive verification for groups of FTO families."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import argparse,gzip,json,subprocess,tempfile

from emit_lean_family import packed
from extend23 import check,inverse,rename
from family_wave_seams import reduce
from ledger import verify
from model import ROOT,allow,corner_tree,frames,group_actions,play,require,solved,step
from neighbor_seeds import canonical
from run import fmt,parse

HERE=Path(__file__).resolve().parent
R=HERE/'results'
GAPS=R/'global-return-gaps.tsv'
SAVED=R/'family-wave/batch'
CS=sorted(corner_tree())
A=group_actions()


def capacity():
    """Count descriptions even if every suffix image and prefix were unique."""
    census=json.loads((R/'symmetry-census.json').read_text())
    histogram=census['full_state_classes_by_stabilizer']
    total=sum(histogram.values())
    require(sum(n*(576//int(s)) for s,n in histogram.items())==
            239500800*369600**2*11520,'census volume')
    v=[1]*16
    balls=[1]
    for _ in range(12):
        balls.append(balls[-1]+sum(v))
        v=[sum(v[m]*allow[16*m+k] for m in range(16)) for k in range(16)]
    count=json.loads((SAVED/'bench.json').read_text())['measurements']['all7fast']['rows']
    upper=sum(balls)*1448*11520
    require(upper<total,'capacity')
    print('state orbits',total,'prefix balls',balls,'seven-turn ceiling',count*balls[7],
          'all splits through twelve ceiling',upper,flush=True)


def inputs(file):
    return [row.split() for row in file.read_text().splitlines()]


def compare_prior(prior,done):
    raw=prior.read_bytes()
    old=raw.decode().splitlines()
    keys={bytes.fromhex(b) for b in old}
    require(len(keys)==len(old) and all(len(b)==36 for b in keys),'snapshot')
    overlap=[i for i,b in done.items() if b in keys]
    combined=keys.union(done.values())
    print('prior',len(keys),'sha256',sha256(raw).hexdigest(),'overlap',overlap,
          'new',len(combined)-len(keys),'combined',len(combined),flush=True)


def collect(d,archive,jobs):
    keep=defaultdict(list)
    for log,queries,depth,short in jobs:
        rows=inputs(queries)
        seen=set()
        for line in inputs(d/log):
            i,c,r,h,g=map(int,line[:5])
            u=parse(line[5])
            require(len(line)==6 and 0<=i<len(rows) and str(c) in rows[i][3:] and
                    0<=g<576 and 0<=h<576 and 0<=r<1448*11520 and len(u)<=depth,'bad receipt')
            require((i,c) not in seen,'duplicate')
            seen.add((i,c))
            keep[r].append((log,CS[c]+bytes.fromhex(rows[i][0]),u,h,g,depth,short))
    answers=defaultdict(dict)
    with (archive/'complete.txt').open('rb') as f:
        for i in range(1448):
            tag,b=f.readline().split()
            require(tag==b'FTO1','header')
            base=bytes.fromhex(b.decode())
            for c in range(11520):
                v=f.readline()
                r=i*11520+c
                if r not in keep:continue
                z=CS[c]+base
                original=parse(v.strip().decode())
                check(z,original)
                for log,x,u,h,g,depth,short in keep.pop(r):
                    w=reduce(original) if short else original
                    j=max(0,len(w)+depth-23)
                    p,l=A[h]
                    t,k=A[g]
                    require(step(l,step(play(z,w[:j]),p))==step(k,step(play(x,u),t)),'join')
                    result=u+rename(inverse(t),rename(p,w[j:]))
                    check(x,result)
                    answers[log][x]=result
        require(not keep and not f.read(),'missing source')
    return answers


def emit(path,bank):
    path.write_text(''.join(x.hex()+'\t'+fmt(w)+'\n' for x,w in sorted(bank.items())))


def prove(d,b,raw):
    data=gzip.compress(raw,mtime=0)
    info=verify(-1,data)
    require(info[2]==b.hex() and info[3]==11520 and canonical(b)[0]==b,'family')
    paths=[parse(s) for s in raw.decode().splitlines()[1:]]
    goals=packed(frames.index(play(c+b,w)) for c,w in zip(CS,paths,strict=True))
    cols=',\n'.join(packed(v) for v in zip(*(bytes(w).ljust(23,b'\xff') for w in paths),strict=True))
    src=f"""import Fto.Lower.GlobalRadius
namespace Fto.Examples.FamilyWaveBatch
open Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24]+b)}
def goals : Nat := {goals}
def turns : List Nat := [{cols}]
theorem valid : Sliced.good ⟨11520, GlobalFamily.rows base, goals, turns⟩ = true :=
  by decide +kernel
theorem family {{s t : State}} (hs : legal s) (orbit : Orbit.From (· = base) t)
    (hb : Fibre.sameBase s t) : within s 23 :=
  GlobalRadius.cover (n:=23) (r:=0) base (by decide +kernel) goals turns valid (by decide)
    hs ⟨[],t,by decide,orbit,hb⟩
#print axioms family
end Fto.Examples.FamilyWaveBatch
"""
    (d/'Family.lean').write_text(src)
    p=subprocess.run(['lean','-j1','--stdin'],input=src,text=True,capture_output=True,cwd=ROOT/'lean')
    log=p.stdout+p.stderr
    require(p.returncode==0 and ' '.join(log.split())==
            "'Fto.Examples.FamilyWaveBatch.family' depends on axioms: [propext, Classical.choice, Quot.sound]",log[:1200])
    return dict(body=b.hex(),sha256=sha256(raw).hexdigest(),lean=sha256(src.encode()).hexdigest(),
                rows=info[3],max_length=info[4],at_23=info[5])


def trace(d,archive,queries,solutions):
    script=HERE/'global_trace.cpp'
    subprocess.run(['c++','-O3','-std=c++17','-march=native','-DFTO_EXTRA_RING',script,'-o',d/'trace'],check=True)
    for k in ['complete.txt','model']:
        (d/k).symlink_to((archive/k).resolve())
    (d/'wanted.txt').write_text(''.join(b.hex()+'\n' for b in queries))
    (d/'individual.tsv').write_bytes(b''.join((R/name).read_bytes() for name in
            ['global-gaps-answers.tsv','global-gaps-derived.tsv','global-splice-answers.tsv']))
    emit(d/'extra.tsv',solutions)
    subprocess.run([d/'trace'],check=True,cwd=d)


def selections():
    rows=inputs(GAPS)
    require(len(rows)==663 and sum(len(r)-3 for r in rows)==34507,'gap list')
    return rows


def jobs(seven_only=False):
    tasks=[('a4',GAPS,4,False),('a5',GAPS,5,False),('q5',GAPS,5,True),
           ('all6fast',GAPS,6,True),('all7fast',GAPS,7,True)]
    return tasks[-1:] if seven_only else tasks


def summarize(answers):
    bank={}
    stats=[]
    for label,a in answers.items():
        for x,w in a.items():
            if x not in bank or (len(w),w)<(len(bank[x]),bank[x]):
                bank[x]=w
        stats.append((label,len(a),len(bank),len({x[24:] for x in a})))
    completed={}
    missing=[]
    for i,(b,_,_,*rows) in enumerate(selections()):
        body=bytes.fromhex(b)
        left=[k for k in rows if CS[int(k)]+body not in bank]
        if left:
            missing.append((i,len(left)))
        else:
            completed[i]=body
    print('hits, union, families touched',stats,flush=True)
    print('all gaps supplied',list(completed),'remaining',sum(n for i,n in missing),flush=True)
    return bank,completed


def checked_sources(d,archive,prior=None,seven_only=False):
    t=perf_counter()
    tasks=jobs(seven_only)
    data=collect(d,archive,tasks)
    bank,done=summarize({name:data[name] for name,*_ in tasks})
    print('recovered and verified in',perf_counter()-t,flush=True)
    emit(d/'hits.tsv',bank)
    if prior:compare_prior(prior,done)
    return bank,done


def control(d):
    for left,right in [('few-ad','few-fw'),('sample-ad','sample-sc'),
                       ('s7','plain7'),('s7','guard1'),('s7','guard2')]:
        require(sorted((d/left).read_bytes().splitlines())==
                sorted((d/right).read_bytes().splitlines()),'comparison '+left+' '+right)


def search(d,archive,compare,seven_only=False):
    from family_wave_join import projection
    from model import moves
    from twist_packed import model
    d.mkdir(parents=True)
    a=d/'source'
    a.mkdir()
    if archive:
        (a/'complete.txt').symlink_to(archive.resolve()/'complete.txt')
    else:
        from orbit_feed import generate
        from global_inverse import feed
        generate(d/'feed')
        feed(d/'feed',a)
    require(sha256((a/'complete.txt').read_bytes()).hexdigest()==
            '3949cc0f2a149bb9b4b10972f609d722e170dad4387faca8361810dd068076c7','archive digest')
    (a/'model').write_bytes(solved+b''.join(moves+frames+CS)+b''.join(p+c for p,c in A))
    (d/'stickers').write_bytes(projection())
    model(d)
    for src,binary in [('batch','lookup'),('batch_audit','replay')]:
        subprocess.run(['c++','-std=c++17','-O3','-pthread','-march=native',
                        HERE/f'family_wave_{src}.cpp','-o',d/binary],check=True)
    rows=selections()
    def request(name,lines):
        p=d/name
        p.write_text(''.join(' '.join(row)+'\n' for row in lines))
        return p
    def execute(label,file,depth,short,method='adaptive',layers=0):
        print(label,flush=True)
        with (d/label).open('xb') as out,(d/(label+'.log')).open('x') as log:
            subprocess.run([d/'lookup',d/'model',a/'complete.txt',file,str(depth),'2',
                            'short' if short else 'raw',method,str(layers)],check=True,
                           stdout=out,stderr=log)
        print((d/(label+'.log')).read_text(),flush=True)
    for label,q,depth,short in jobs(seven_only):
        execute(label,q,depth,short,layers=2 if depth>=6 else 0)
    if compare:
        sample=request('sample',rows[:12])
        for method,tag in [('adaptive','ad'),('scalar','sc')]:
            execute('sample-'+tag,sample,4,False,method)
        all_rows=[[r[0],r[1],'0'] for r in rows]
        few=request('few',all_rows[:12])
        for method,tag in [('adaptive','ad'),('batch','fw')]:
            execute('few-'+tag,few,5,False,method)
        short=request('short',[r for r in rows if len(r)<=12])
        execute('plain7',short,7,True)
        for n,name in enumerate(['s7','guard1','guard2']):
            execute(name,short,7,True,'adaptive' if n else 'batch',n)
        control(d)
        full=request('whole',all_rows)
        execute('full-ad',full,5,False)
        log=subprocess.check_output([d/'replay',a/'model',d/'stickers',a/'complete.txt',
                                     full,d/'full-ad','5'],text=True)
        require('checked 7580441 complete 0' in log,'full panel')
        (d/'full-replay.log').write_text(log)
        print(log,flush=True)
    return a


def make_bundle(d,archive,prior=None,seven_only=False):
    start=perf_counter()
    bank,done=checked_sources(d,archive,prior,seven_only)
    out=d/'proofs'
    out.mkdir()
    payload=(d/'hits.tsv').read_bytes()
    (out/'hits.tsv.gz').write_bytes(gzip.compress(payload,mtime=0))
    working=d/'ledgers'
    working.mkdir()
    trace(working,archive,done.values(),bank)
    report=dict(gaps_sha256=sha256(GAPS.read_bytes()).hexdigest(),
                hits_sha256=sha256(payload).hexdigest(),families={})
    for i,b in done.items():
        raw=(working/(b.hex()+'.txt')).read_bytes()
        info=prove(working,b,raw)
        print('verified',i,info,flush=True)
        (out/f'{i}.txt.gz').write_bytes(gzip.compress(raw,mtime=0))
        report['families'][str(i)]=info
    (out/'proofs.json').write_text(json.dumps(report,indent=2)+'\n')
    print('recovery, reconstruction and proof seconds',perf_counter()-start)


def replay(d,prior=None):
    info=json.loads((d/'proofs.json').read_text())
    require(info['gaps_sha256']==sha256(GAPS.read_bytes()).hexdigest(),'gaps digest')
    raw=gzip.decompress((d/'hits.tsv.gz').read_bytes())
    require(sha256(raw).hexdigest()==info['hits_sha256'],'solutions digest')
    wanted={CS[int(k)]+bytes.fromhex(b) for b,_,_,*ks in selections() for k in ks}
    bank={}
    for line in raw.decode().splitlines():
        key,seq=line.split()
        x=bytes.fromhex(key)
        require(x in wanted and x not in bank,'unexpected or duplicate')
        bank[x]=parse(seq)
        check(x,bank[x])
    _,done=summarize({'archive':bank})
    require(set(map(str,done))==set(info['families']),'completed list')
    if prior:compare_prior(prior,done)
    with tempfile.TemporaryDirectory() as temp:
        for i,b in done.items():
            data=gzip.decompress((d/f'{i}.txt.gz').read_bytes())
            require(prove(Path(temp),b,data)==info['families'][str(i)],'proof mismatch')
            print('Lean verified',i,b.hex(),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,help='new output directory for a fresh search')
    parser.add_argument('--compare',action='store_true')
    parser.add_argument('--seven-only',action='store_true',help='skip shorter prefix comparisons')
    parser.add_argument('--archive',type=Path,help='directory with frozen complete.txt')
    parser.add_argument('--prior',type=Path,help='optional one-key-per-line canonical body list')
    args=parser.parse_args()
    capacity()
    if args.run:
        d=args.run.resolve()
        a=search(d,args.archive,args.compare,args.seven_only)
        make_bundle(d,a,args.prior,args.seven_only)
    else:
        require(not (args.compare or args.archive or args.seven_only),'search options need --run')
        replay(SAVED,args.prior)


if __name__=='__main__':
    main()
