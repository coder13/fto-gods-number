"""Share one immutable reverse index across independent canonical jobs."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
from time import monotonic
from types import SimpleNamespace
from axis import catalog
from campaign import report, schedule
from model import moves, frames, stabilizer, tables, solved, play, require, seconds, close_corners
from prefix23 import checked
from orbit_prefix import openings
from run import (execute_shard, parse, receipt, read, write, sources, validate,
                 check_receipt, digest, prefix_count, take)


def run(a,race=None):
    started=monotonic()
    execute=execute_shard
    if a.target_23 and a.merge and a.radius==11 and min(a.indices)>=31:
        from target_stream import execute_target
        execute=execute_target
    if a.adaptive_openings:
        from adaptive_order import Feedback,prepare
        feedback=Feedback()
    a.dir.mkdir(parents=True,exist_ok=True)
    bodies=list(catalog())
    if a.extra:
        for line in a.extra.read_text().splitlines():
            n,g,w=line.split()
            bodies.append((w,int(g),int(n)))
    if a.adaptive_openings and a.seed and (a.seed/'ordering.json').is_file():
        restored=feedback.restore(a.seed/'ordering.json',bodies,set(a.indices))
        print('restored-ordering',restored,flush=True)
    engine=a.engine.resolve()
    fingerprint=digest(engine)
    jobs=[]
    for index in a.indices:
        base,order,_=bodies[index]
        root=play(solved,parse(base))
        pair=index<31
        mask=sum(1<<m for m in (seconds(base) if pair else stabilizer(base)[1]))
        p=dict(base=base,split=4,depth=a.depth,radius=a.radius,fast=a.radius>6,
               batch=a.batch,pair=pair,orbit=True,engine=fingerprint,sources=sources(),
               schema='corner-batch-3')
        p['shards']=prefix_count(p)
        validate(p)
        jobs.append((index,root,mask,p))
    model=a.dir/'model'
    model.write_bytes(tables())
    position=a.dir/'initial'
    position.write_bytes(bytes(x-24 for x in jobs[0][1][24:]))
    cmd=[engine,model,position,a.depth,a.radius,4,jobs[0][3]['shards'],a.batch,
         int(a.radius>6),1 if jobs[0][3]['pair'] else jobs[0][2],jobs[0][2] if jobs[0][3]['pair'] else 0]
    if a.merge:
        table=a.dir/'corners'
        table.write_bytes(b''.join(x[:24] for x in [*moves,*frames]))
        cmd.append(table)
    with subprocess.Popen(list(map(str,cmd)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          text=True) as proc:
        try:
            solved_ids=set()
            for i,root,mask,baseplan in jobs:
                # Only the current body needs resident corner rows. Completed
                # families are represented by durable receipts and solved_ids.
                covered=set()
                pilots={}
                checked23={}
                shallow={}
                if a.seed:
                    from pilot_rows import load_rows
                    for depth in (22,23):
                        folder=a.seed/f'axis{i}.{depth}'
                        if folder.is_dir() and not (a.distance_counts and depth==23):
                            prior,words=load_rows(folder,baseplan['base'],depth,
                                sizes=shallow if a.adaptive_openings and depth==22 else None)
                            pilots[depth]=(prior,close_corners(baseplan['base'],words))
                if a.target_23:
                    for _,rows in pilots.values():
                        covered.update(rows)
                    # CPU screens provide additional witnesses only. Validate
                    # each physical word against this exact body before use.
                    extra=a.seed/f'axis{i}.tsv' if a.seed else None
                    if extra and extra.is_file():
                        from audit_rows import extra_words
                        before=len(covered)
                        keys={key for key,_ in extra_words(extra,root[24:])}
                        covered.update(close_corners(baseplan['base'],keys))
                        print('cpu-seeded',i,len(covered)-before,flush=True)
                    if i>=31:
                        from cpu_assist import supplied
                        before=len(covered)
                        for words,_ in supplied(a.dir/f'axis{i}.23',i,baseplan['base']):
                            covered.update(close_corners(baseplan['base'],words))
                        if len(covered)>before:
                            print('cpu-added',i,len(covered)-before,flush=True)
                    active=race if not (a.dir/f'axis{i}.23/assist.json').exists() else None
                    if active is not None:
                        active.begin(i,baseplan['base'])
                    for previous_depth in (22,23):
                        old=a.dir/f'axis{i}.{previous_depth}'
                        if (old/'plan.json').is_file():
                            from pilot_rows import load_rows
                            _,words=load_rows(old,baseplan['base'],previous_depth,
                                checked=checked23 if previous_depth==23 else None)
                            covered.update(close_corners(baseplan['base'],words))
                for depth in ([23] if a.target_23 else [a.sample_depth] if a.sample else
                              [a.depth-1,a.depth] if a.depth>4 else [a.depth]):
                    if i in solved_ids:
                        continue
                    d=a.dir/f'axis{i}.{depth}'
                    d.mkdir(exist_ok=True)
                    p=dict(baseplan,depth=depth)
                    path=d/'plan.json'
                    if not path.exists():
                        write(path,p)
                    require(read(path)==p,'changed plan')
                    ids=checked(p['base'],4) if p['pair'] else openings(p["base"])
                    if a.tight and not p['pair']:
                        from check_openings import reduced
                        ids=reduced(p['base'])[0]
                    args=SimpleNamespace(dir=d,replay=False,merge=a.merge)
                    header=[depth,p['shards'],mask]+[x-24 for x in root[24:]]
                    print('body' if p['pair'] else 'orbit',*header,file=proc.stdin,flush=True)
                    require(list(map(int,take(proc.stdout,'ready')))==header,'body mismatch')
                    print('start',i,depth,len(ids),'elapsed',monotonic()-started,flush=True)
                    fresh=set()
                    order=schedule(len(ids))
                    if a.sample:
                        # Short pilots spread probes across the ordinary
                        # 24-shard opening sample. Only positives transfer.
                        require(a.sample<len(order),'sample too large')
                        if a.sample<24:
                            order=[order[(2*j+1)*24//(2*a.sample)] for j in range(a.sample)]
                        else:
                            order=order[:a.sample]
                    if depth in pilots:
                        prior,rows=pilots[depth]
                        covered.update(rows)
                        # Delay previously sampled prefixes but include every one
                        # if any row survives the rest of the search.
                        order.sort(key=lambda j: ids[j] in prior)
                        print('seeded',i,depth,len(prior),len(covered),flush=True)
                    if len(covered)==11520 and not a.all_shards and not a.distance_counts:
                        if depth in pilots or a.target_23:
                            print('progress',i,depth,0,len(ids),11520,monotonic()-started,flush=True)
                            if a.target_23:
                                print('supplied',i,depth,0,len(ids),flush=True)
                            solved_ids.add(i)
                            continue
                    prior_covered=set(covered)
                    policy=None
                    if a.adaptive_openings and not any(d.glob('[0-9]*.json')):
                        policy=prepare(ids,order,p['base'],covered,feedback,i,
                                       bodies[i][1],pilots,a.seed,shallow=shallow)
                        order=policy
                    for k,j in enumerate(order,1):
                        if monotonic()-started>=a.seconds:
                            raise SystemExit(2)
                        if a.reserve_mib and k%24==1 and shutil.disk_usage(d).free < a.reserve_mib*2**20:
                            print('disk reserve reached',i,depth,k,flush=True)
                            raise SystemExit(3)
                        idx=ids[j]
                        f=receipt(d,idx)
                        if idx in checked23:
                            # Same family, same plan (checked above), same
                            # checksummed bytes as in the initial full replay.
                            from pilot_rows import resume_hits
                            hits=resume_hits(f,checked23[idx])
                        elif f.exists():
                            hits=check_receipt(p,idx,read(f),root)
                        else:
                            hits=execute(proc,args,p,root,idx,started)['hits']
                        if policy is not None:
                            policy.observe(idx,hits)
                        fresh.update(hits)
                        closed=covered
                        before=len(closed)
                        unseen=hits.keys()-closed
                        if unseen:
                            closed.update(close_corners(p['base'],unseen))
                        if a.target_23 and active is not None:
                            if active.update(closed,d,final=k==len(ids)):
                                print('cpu-assisted',i,k,len(active.solutions),flush=True)
                            elif k==len(ids):
                                prior_covered.update(active.found & covered)
                        if k%24==0 or k==1 or before<11520==len(closed):
                            print('progress',i,depth,k,len(ids),len(closed),monotonic()-started,flush=True)
                        if len(closed)==11520 and a.distance_counts and depth==23:
                            print('witnessed',i,depth,k,len(ids),flush=True)
                            solved_ids.add(i)
                            break
                        if len(closed)==11520 and not a.all_shards and not a.distance_counts:
                            if a.target_23:
                                print('supplied',i,depth,k,len(ids),flush=True)
                            solved_ids.add(i)
                            break
                        if (not a.all_shards and not a.distance_counts and depth==22 and 23 in pilots
                                and len(closed|pilots[23][1])==11520):
                            # Trigger separate audits for the two lengths. This
                            # is not exhaustion of the depth-22 openings.
                            print('sufficient',i,depth,k,len(ids),len(closed),flush=True)
                            break
                    else:
                        if a.sample:
                            print('sampled',i,depth,k,len(ids),len(closed),
                                  monotonic()-started,flush=True)
                            continue
                        require(prior_covered | close_corners(p['base'],fresh)==covered,'lost earlier positives')
                        if a.all_shards:
                            require(covered==close_corners(p['base'],fresh),
                                    'pilot or earlier solution missing from exhaustive search')
                        report(d,p,root,ids)
                        print('completed',i,depth,'unresolved',11520-len(covered),flush=True)
                        if (a.all_shards or a.distance_counts) and len(covered)==11520:
                            solved_ids.add(i)
                            continue
                        if depth==23:
                            if a.target_23:
                                from model import corner_tree,witness
                                c=next(c for c in sorted(corner_tree())
                                       if c.hex() not in covered)
                                path=witness(parse(p['base']),c)
                                require(play(solved,path)==c+root[24:],'candidate legality')
                                print('candidate',i,c.hex(),'unresolved',
                                      11520-len(covered),flush=True)
                            print('review required',i,flush=True)
                            proc.stdin.close()
                            require(not proc.stdout.read() and proc.wait()==0,'worker failed')
                            return
            proc.stdin.close()
            require(not proc.stdout.read() and proc.wait()==0,'worker failed')
        finally:
            if proc.poll() is None:
                proc.kill()


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dir',type=Path)
    ap.add_argument('indices',nargs='+',type=int)
    ap.add_argument('--tight',action='store_true',help='use physical four-turn minima on additional families')
    ap.add_argument('--merge',action='store_true')
    ap.add_argument('--all-shards',action='store_true',
                    help='finish every required shard to measure shortest distances')
    ap.add_argument('--distance-counts',action='store_true',
                    help='exhaust depth 22, then stop at depth 23 once all rows have witnesses')
    ap.add_argument('--adaptive-openings',action='store_true',
                    help='compare opening orders on complete target windows')
    ap.add_argument('--target-23',action='store_true',
                    help='search only through 23, stopping each family once supplied')
    ap.add_argument('--extra',type=Path,help='additional families from lifts.py, numbered from 31')
    ap.add_argument('--engine',type=Path,required=True)
    ap.add_argument('--depth',type=int,default=23)
    ap.add_argument('--batch',type=int,default=65536)
    ap.add_argument('--radius',type=int,default=11)
    ap.add_argument('--seconds',type=int,default=12600)
    ap.add_argument('--reserve-mib',type=int,default=0,help='stop before filling a shared disk')
    ap.add_argument('--sample',type=int,default=0,
                    help='screen only the first N scheduled shards per family')
    ap.add_argument('--sample-depth',type=int,choices=(22,23),default=22)
    ap.add_argument('--seed',type=Path,help='positive-only depth-22 and depth-23 pilots')
    ap.add_argument('--cpu-helper',type=Path,help='optional target-cpu executable')
    src=ap.add_mutually_exclusive_group()
    src.add_argument('--cpu-tables',type=Path,help='existing CPU pruning tables')
    src.add_argument('--cpu-in-memory',action='store_true',help='generate pruning tables alongside GPU startup')
    ap.add_argument('--cpu-threads',type=int,default=2)
    ap.add_argument('--cpu-ms',type=int,default=30000)
    ap.add_argument('--cpu-left',type=int,default=1,help='start an attempt at this many remaining corners')
    a=ap.parse_args()
    require(a.sample>=0 and (not a.sample or a.depth==23),'sample settings')
    require(not a.distance_counts or (a.depth==23 and not a.all_shards and not a.sample),
            'distance count settings')
    require(not a.adaptive_openings or
            (a.target_23 and a.radius==11 and a.tight and min(a.indices)>=31),
            'adaptive order requires tight additional-family target-23 at radius 11')
    require(not a.target_23 or (a.depth==23 and not a.all_shards and
                                not a.distance_counts and not a.sample),'target settings')
    require(not a.seed or (not a.sample and a.depth==23 and min(a.indices)>=31),
            'pilot requires an additional-family search through 23')
    require(__debug__ and len(set(a.indices))==len(a.indices) and min(a.indices)>=0,'indices')
    require(bool(a.cpu_helper)==bool(a.cpu_tables or a.cpu_in_memory),'supply a helper and one CPU table source')
    if a.cpu_helper:
        from cpu_assist import helper,Race
        require(a.target_23 and min(a.indices)>=31,'CPU only for positive target search')
        with helper(a.cpu_helper,a.cpu_tables,a.cpu_threads,a.cpu_ms) as cpu:
            if cpu is not None:
                print('cpu-starting',a.cpu_threads,a.cpu_ms,a.cpu_left,
                      'in-memory' if a.cpu_in_memory else 'cached',flush=True)
            run(a,Race(cpu,a.cpu_ms,a.cpu_left) if cpu is not None else None)
    else:
        run(a)
