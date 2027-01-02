"""Shared centre lookup on a fixed queue. Credit only replayed positive solutions."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
from subprocess import run

from family_wave_many import CS,HERE,build,check,encode,panels,recover,rename_back,require
from family_wave_rewrite import certificate
from global_checker_panel_index import GROUP,act
from neighbor_seeds import canonical

PILOTS=[248862,99549]
BASE=HERE/'results/global-checker-demand-meet'
LEAN=HERE.parents[1]/'lean/Fto/Lower/GlobalCheckerMeet.lean'
ARCHIVE=BASE.with_suffix('.tsv.gz')


def inputs(path):
    raw=path.read_bytes()
    digest=json.loads((HERE/'results/global-checker-demand-index.json').read_text())['queue_sha256']
    require(sha256(raw).hexdigest()==digest,'different queue')
    queue=[bytes.fromhex(line.split()[-1]) for line in raw.decode().splitlines()]
    bodies={}
    lookup={}
    for j,x in enumerate(queue):
        b=x[24:]
        if b not in bodies:
            key=canonical(b)[0]
            choices=[i for i in range(len(GROUP)) if act(i,24,60)(b)==key]
            require(len(choices)==4,'unexpected body stabilizer')
            bodies[b]=key,choices
        key,choices=bodies[b]
        for i in choices:
            y=act(i,0,60)(x)
            require(y[24:]==key and lookup.setdefault(y,(j,i))[0]==j,'ambiguous target')
    items=sorted({key for key,_ in bodies.values()})
    require((len(queue),len(bodies),len(items),len(lookup))==(5206,619,310,5206),'queue shape')
    return digest,queue,items,lookup


def choose(scores):
    # Independent of any hit. Exclude the two exploratory groups.
    pool={}
    for line in scores:
        f,h,l,t,r=map(int,line.split())
        cost=12*l+r
        if (h==1 and 48*45_000_000<=cost<48*55_000_000 and
            r<=48*40_000_000 and f not in PILOTS):
            pool[f]=(t*r//cost,cost)
    top=sorted(pool,key=lambda f:(-pool[f][0],f))[:12]
    used=set(top)
    pairs=[]
    for f in top:
        t,c=pool[f]
        choices=[j for j,(u,b) in pool.items() if j not in used and abs(b-c)*1000<=c]
        require(choices,'no matched controls')
        g=min(choices,key=lambda j:sha256(f'group-{f}-{j}'.encode()).digest())
        used.add(g)
        pairs.append([f,g])
    return pairs


def emit(answers):
    return ("""import Fto.Sliced
namespace Fto.Examples.CheckerMeet
open Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
"""+certificate('hits',answers,23)+'end Fto.Examples.CheckerMeet\n').encode()


def groups(path,items):
    lines=[]
    rows=set()
    for line in path.read_bytes().splitlines(keepends=True):
        if line.startswith(b'hit '):
            j,k=map(int,line.split()[1:3])
            require(0<=j<len(items) and 0<=k<len(CS) and (j,k) not in rows,'row')
            rows.add((j,k))
            lines.append(line)
        elif line.startswith(b'group '):
            f,p,n,l,r,c,b,d=map(int,line.split()[1:])
            require(d==len(lines) and n>=l and b>=d and b>=c,'group')
            yield f,dict(group=f,plans=p,expanded=n,left=l,right=r,matched=c,restored=b,
                         rows=d,receipt_sha256=sha256(b''.join(lines)).hexdigest()),lines
            lines=[]
            rows=set()
    require(not lines,'truncated group')


def union(items,rows,answers):
    """All starts from the 26 groups. No credit for reference-only panels."""
    from global_checker_panel_positive import banks
    from global_checker_strata import ledger

    done,snapshot=ledger(None)
    info=json.loads((HERE/'results/global-checker-panel-index.json').read_bytes())
    require(snapshot['keys_sha256']==info['snapshot'] and not done.intersection(items),
            'completed family overlap')
    # The body is canonical before the query. There are only four ways
    # to move one corner row to another while leaving this body in place.
    stabilizers={b:[act(i,0,24) for i in range(len(GROUP)) if act(i,24,60)(b)==b]
                 for b in items}
    require(all(len(g)==4 for g in stabilizers.values()),'body actions')
    norms={}
    for x in rows:
        orbit={op(x[:24]) for op in stabilizers[x[24:]]}
        require(len(orbit) in (1,2,4),'corner orbit')
        norms[min(orbit)+x[24:]]=4//len(orbit)
    prior=set()
    for bank in banks():
        for x in bank:
            b=canonical(x[24:])[0]
            if b in stabilizers:
                prior.add(min(act(i,0,24)(x[:24]) for i in range(len(GROUP))
                              if act(i,24,60)(x[24:])==b)+b)
    original=set()
    for x in answers:
        b=canonical(x[24:])[0]
        original.add(min(act(i,0,60)(x) for i in range(len(GROUP)) if act(i,24,60)(x[24:])==b))
    require(len(original)==len(answers) and original<=norms.keys() and not original&prior and
            all(norms[x]==4 for x in original),'target union')
    extra=Counter(h for x,h in norms.items() if x not in prior)
    old=info['explicit_sources']
    total=Counter({int(k):n for k,n in old['union_by_order'].items()})+extra
    mass=lambda counts:sum(n*(48//h) for h,n in counts.items())
    require(mass(total)==old['union_positions']+mass(extra),'union weight')
    require(norms.keys()<=rows.keys() and sum(4//h for h in norms.values())==len(rows),
            'missing symmetric row')
    archive=''.join(f'{x.hex()}\t{"".join(format(m,"x") for m in rows[x])}\n'
                    for x in sorted(norms)).encode()
    return archive,dict(panel_snapshot=info['snapshot'],raw_starts=len(rows),classes=len(norms),
                ledger_sha256=sha256(archive).hexdigest(),
                classes_sha256=sha256(b''.join(sorted(norms))).hexdigest(),
                max_covered_rows_per_body=max(Counter(b[24:] for b,h in norms.items()
                                                      for _ in range(4//h)).values()),
                overlap=len(prior&norms.keys()),additional_by_order=dict(sorted(extra.items())),
                additional_positions=mass(extra),union_classes=sum(total.values()),
                union_positions=mass(total),union_by_order=dict(sorted(total.items())),
                symmetric_remaining=sum(info['outside_all_inputs'].values())-extra[4])


def audit(folder,source,full=False):
    digest,queue,items,lookup=source
    require((folder/'bodies').read_bytes()==encode(items) and
            (folder/'queue.bin').read_bytes()==b''.join(queue),'inputs')
    scores=(folder/'scores').read_bytes()
    pairs=choose(scores.splitlines())
    order=PILOTS+[i for pair in pairs for i in pair]
    arms=['pilot']*2+['chosen','control']*len(pairs)
    by_group={}
    hits={a:set() for a in arms}
    stats=[]
    answers={}
    rows={}
    ref=b''.join(s for s in (folder/'reference').read_bytes().splitlines(True) if s.startswith(b'hit '))
    baseline=recover(items,ref,10,13)
    for name in ('trial','panel'):
        for f,info,lines in groups(folder/name,items):
            arm=arms[len(stats)]
            require(f==order[len(stats)] and f not in by_group,'order')
            require(info['expanded']==4*info['left'] and info['restored']==4*info['matched'],'factor')
            kept=[]
            for line in lines:
                j,k=map(int,line.split()[1:3])
                y=CS[k]+items[j]
                if full or f==PILOTS[0] or y in lookup:
                    kept.append(line)
            chunk=recover(items,b''.join(kept),10,13)
            for y,w in chunk.items():
                if y not in rows or len(w)<len(rows[y]):rows[y]=w
            if f==PILOTS[0]:
                require(chunk.keys()==baseline.keys(),'reference mismatch')
            found=set()
            for y,w in chunk.items():
                if y not in lookup:continue
                j,i=lookup[y]
                x=queue[j]
                solution=rename_back(GROUP[i][0],w)
                check(x,solution)
                found.add(j)
                if j not in answers or len(solution)<len(answers[j][0]):
                    answers[j]=solution,f
            hits[arm].update(found)
            by_group[f]=found
            stats.append(dict(**info,arm=arm,ids=sorted(found)))
    require(list(by_group)==order,'incomplete sample')
    totals={}
    for a,ids in hits.items():
        batch=[s for s in stats if s['arm']==a]
        totals[a]=dict(groups=len(batch),distinct=len(ids),
                       **{k:sum(info[k] for info in batch) for k in
                          ('expanded','left','right','matched','restored','rows')})
    text=''.join(f'{j}\t{queue[j].hex()}\t{"".join(format(m,"x") for m in w)}\t{f}\n'
                 for j,(w,f) in sorted(answers.items())).encode()
    summary=dict(queue_sha256=digest,scores_sha256=sha256(scores).hexdigest(),
                 tsv_sha256=sha256(text).hexdigest(),input=len(queue),families=len(items),
                 solved=len(answers),remaining=len(queue)-len(answers),totals=totals,
                 lengths=sorted(Counter(len(w) for w,_ in answers.values()).items()),
                 groups=stats)
    archive=None
    if full:archive,summary['union']=union(items,rows,[queue[i] for i in answers])
    return text,summary,archive


def compare_free(folder):
    bodies=panels()['far']
    require((folder/'far').read_bytes()==encode(bodies),'far inputs')
    ref=b''.join(s for s in (folder/'far-ref').read_bytes().splitlines(True) if s.startswith(b'hit '))
    [(f,info,lines)]=groups(folder/'far-test',bodies)
    require(f==PILOTS[0] and info['expanded']==info['left'] and
            recover(bodies,b''.join(lines),10,13).keys()==recover(bodies,ref,10,13).keys(),
            'free body control')
    return info


def launch(folder,source):
    _,queue,items,_=source
    build(folder)
    (folder/'bodies').write_bytes(encode(items))
    (folder/'queue.bin').write_bytes(b''.join(queue))
    for name in ('rank','meet'):
        run(['c++','-std=c++17','-O3','-march=native','-pthread',
             HERE/f'global_checker_demand_{name}.cpp','-o',folder/name],check=True)

    def call(out,*args):
        print(out,flush=True)
        with (folder/out).open('xb') as dst, (folder/(out+'.log')).open('xb') as log:
            with (folder/'queue.bin').open('rb') as src:
                run(list(map(str,args)),cwd=folder,stdin=src,stdout=dst,stderr=log,check=True)

    call('scores',folder/'rank','model','bodies',len(items))
    pairs=choose((folder/'scores').read_bytes().splitlines())
    for name,n,a,b,ids in [('bodies',len(items),'reference','trial',PILOTS),
                           ('far',56,'far-ref','far-test',PILOTS[:1])]:
        call(a,folder/'many','model',name,n,1,1,ids[0],1,n,0,10,13,'screen')
        call(b,folder/'meet','model',name,n,10,13,*ids)
    call('panel',folder/'meet','model','bodies',len(items),10,13,
         *(i for pair in pairs for i in pair))


def verify(text,summary,source=None):
    info=json.loads(summary)
    manifest=json.loads((HERE/'results/global-checker-demand-index.json').read_bytes())
    require(info['queue_sha256']==manifest['queue_sha256'] and
            info['input']==manifest['outside_panel_evidence'] and
            sha256(text).hexdigest()==info['tsv_sha256'],'provenance')
    groups={row['group']:set(row['ids']) for row in info['groups']}
    answers={}
    ids=set()
    for line in text.decode().splitlines():
        j,x,w,f=line.split()
        j,x,w=int(j),bytes.fromhex(x),[int(c,16) for c in w]
        require(0<=j<info['input'] and j not in ids and x not in answers and
                j in groups[int(f)],'solution identity')
        if source:require(source[1][j]==x,'candidate mismatch')
        check(x,w)
        answers[x]=w
        ids.add(j)
    require(ids==set.union(*groups.values()) and len(ids)==info['solved'] and
            info['input']-len(ids)==info['remaining'] and
            sorted([list(k) for k in Counter(map(len,answers.values())).items()])==info['lengths'],
            'credit')
    return answers,ids


def audit_ledger(info,answers,export=None):
    raw=gzip.decompress(ARCHIVE.read_bytes())
    require(sha256(raw).hexdigest()==info['ledger_sha256'],'ledger identity')
    rows={}
    for line in raw.decode().splitlines():
        x,w=line.split()
        x,w=bytes.fromhex(x),[int(m,16) for m in w]
        require(x not in rows,'duplicate position')
        check(x,w)
        rows[x]=w
    require(len(rows)==info['classes'] and
            sha256(b''.join(sorted(rows))).hexdigest()==info['classes_sha256'],'ledger keys')
    # Independent of the meeting group scans and their replay order.
    fresh=union({x[24:] for x in rows},expand_rows(rows),answers)[1]
    require(json.loads(json.dumps(fresh))==info,'normalized union')
    if export:
        export.mkdir(parents=True)
        keys=sorted(rows)
        for n,i in enumerate(range(0,len(keys),8192)):
            chunk={x:rows[x] for x in keys[i:i+8192]}
            data=emit(chunk).replace(b'CheckerMeet',f'CheckerMeetPart{n}'.encode())
            (export/f'Part{n:02}.lean').write_bytes(data)
            print(f'Part{n:02}',len(chunk),sha256(data).hexdigest(),flush=True)


def expand_rows(rows):
    # For the counting cross-check only. Noncanonical images are assigned
    # no solutions and are never used to generate a certificate.
    ops={}
    for x in rows:
        b=x[24:]
        if b not in ops:
            require(canonical(b)[0]==b,'noncanonical family')
            ops[b]=[act(i,0,24) for i in range(len(GROUP)) if act(i,24,60)(b)==b]
        orbit={op(x[:24]) for op in ops[b]}
        require(x[:24]==min(orbit),'noncanonical corner')
    expanded={op(x[:24])+x[24:]:None for x in rows for op in ops[x[24:]]}
    expanded.update(rows)
    return expanded


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--queue',type=Path,help='exact prior queue to bind candidate numbering')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--run',type=Path,help='fresh work directory')
    mode.add_argument('--audit',type=Path,help='saved output directory')
    parser.add_argument('--all-rows',action='store_true',help='replay all rows and recompute the union')
    parser.add_argument('--ledger',action='store_true',help='audit the entire compressed ledger')
    parser.add_argument('--emit',type=Path,help='audit and emit separate Lean files in a fresh directory')
    parser.add_argument('--remaining',type=Path,help='export unresolved queue, original format')
    parser.add_argument('--write',action='store_true',help='regenerate the saved research sample')
    args=parser.parse_args()
    source=inputs(args.queue) if args.queue else None
    folder=args.run or args.audit
    table,report=BASE.with_suffix('.tsv'),BASE.with_suffix('.json')
    if folder:
        require(source,'provide --queue')
        require(not args.write or args.all_rows,'regeneration requires --all-rows')
        folder=folder.resolve()
        if args.run:launch(folder,source)
        text,info,archive=audit(folder,source,args.all_rows)
        if not args.all_rows:info['union']=json.loads(report.read_bytes())['union']
        info['free_control']=compare_free(folder)
        summary=(json.dumps(info,indent=2)+'\n').encode()
    else:
        require(not args.write and not args.all_rows,'use --run or --audit')
        text,summary=table.read_bytes(),report.read_bytes()
    answers,ids=verify(text,summary,source)
    if args.all_rows:
        if args.write:ARCHIVE.write_bytes(gzip.compress(archive,mtime=0))
        else:require(gzip.decompress(ARCHIVE.read_bytes())==archive,'ledger mismatch')
    for dest,raw in [(table,text),(report,summary),(LEAN,emit(answers))]:
        if args.write:dest.write_bytes(raw)
        else:require(dest.read_bytes()==raw,f'mismatch in {dest.name}')
    if args.ledger or args.emit:
        audit_ledger(json.loads(summary)['union'],answers,args.emit)
    if args.remaining:
        require(source,'provide --queue')
        data=b''.join(line for j,line in enumerate(args.queue.read_bytes().splitlines(True))
                      if j not in ids)
        with args.remaining.open('xb') as output:output.write(data)
        print('remaining SHA256',sha256(data).hexdigest())
    print('verified',len(ids),'remaining',json.loads(summary)['remaining'])


if __name__=='__main__':
    main()
