"""Resume the same capped decision while skipping independently replayed seeds."""
from pathlib import Path
import argparse,fcntl,gzip,json,os,shutil,signal,time
import shared_v2 as shared
import audit_v2 as audit
import driver
from single_target import check_solution
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True);p.add_argument('--scratch',type=Path,required=True)
    p.add_argument('--model',type=Path,required=True);p.add_argument('--seed',type=Path,action='append',required=True)
    a=p.parse_args();out=a.out.resolve();scratch=a.scratch.resolve();model=a.model.resolve()
    lock=(out/'lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    plan=json.loads((out/'plan.json').read_text())
    if plan['source']!={n:shared.digest(shared.HERE/n) for n in ('multi.cpp','shared.py','driver.py','audit.py')}:
        raise ValueError('original plan source changed')
    if shared.digest(model)!=shared.MODEL_SHA:raise ValueError('model')
    seeds={};masks={g:7 for g in shared.GROUPS}
    for path in a.seed:
        j=json.loads(path.read_text());name=j['target'];w=j['witness']
        group,k=next((g,k) for g,names in shared.GROUPS.items() for k,n in enumerate(names) if n==name)
        checked=check_solution(shared.HERE/'cases'/(name+'.tsv'),[int(c,16) for c in w['solution']],21)
        if checked!=w or name in seeds:raise ValueError('seed mismatch')
        seeds[name]=dict(sha256=shared.digest(path),witness=checked)
        masks[group]&=~(1<<k)
    sp=out/'seed-plan.json'
    seedplan=dict(original_plan=shared.digest(out/'plan.json'),source=shared.digest(shared.HERE/'seeded.py'),seeds=seeds)
    if sp.exists():
        if json.loads(sp.read_text())!=seedplan:raise ValueError('seed plan changed')
    else:sp.write_text(json.dumps(seedplan,indent=2)+'\n')
    rp=out/'repair-plan.json'
    repair=dict(seed_plan=shared.digest(sp),source={n:shared.digest(shared.HERE/n)
        for n in ('multi_v2.cpp','shared_v2.py','audit_v2.py','seeded_v2.py')},
        reason='Right probes repeat for each left build batch; verify a positive multiple.')
    if rp.exists():
        if json.loads(rp.read_text())!=repair:raise ValueError('repair plan changed')
    else:rp.write_text(json.dumps(repair,indent=2)+'\n')
    journal=out/'journal.jsonl'
    events=[json.loads(l) for l in journal.read_text().splitlines()] if journal.exists() else []
    if len(events)%2:raise ValueError('unfinished journal attempt')
    for i in range(0,len(events),2):
        if events[i]['event']!='start' or events[i+1]['event']!='end' or events[i]['attempt']!=events[i+1]['attempt']:
            raise ValueError('journal order')
    spent=sum(e['wall_seconds'] for e in events if e['event']=='end')
    for shard in range(driver.SHARDS):
        first=shard*(shared.N//driver.SHARDS)+min(shard,shared.N%driver.SHARDS)
        count=shared.N//driver.SHARDS+(shard<shared.N%driver.SHARDS)
        for g in shared.GROUPS:
            folder=out/g/f'shard-{shard:02d}'
            if folder.exists():
                m=json.loads((folder/'receipt.json').read_text())
                cfg=m['config'];required=masks[g]
                if cfg[:8]!=[8,2,3,8,'normal',first,count,1] or cfg[8]&required!=required:
                    raise ValueError('prior shard plan')
                masks[g]=m['verified']['remaining']&required
                continue
            if not masks[g]:continue
            left=int(plan['cap_seconds']-spent)
            if left<15:
                print('Wall cap reached; unresolved targets unknown',flush=True)
                finish(out,seeds);return
            attempt=f'{g}-{shard:02d}-{time.time_ns()}';work=scratch/attempt
            driver.append(journal,dict(event='start',attempt=attempt,utc=time.time()))
            start=time.monotonic()
            def alarm(*_):raise TimeoutError('combined wall cap')
            signal.signal(signal.SIGALRM,alarm);signal.alarm(left)
            try:
                m=shared.run(g,work,model,first,count,1,8,2,3,8,left,'normal',masks[g])
                if m['exit']!=0:raise RuntimeError('native incomplete')
                folder.parent.mkdir(exist_ok=True)
                tmp=folder.with_name(folder.name+'.pending');tmp.mkdir()
                for n in ('receipt.json','run.log','run.err'):shutil.copyfile(work/n,tmp/n)
                with (work/'buckets.tsv').open('rb') as src,(tmp/'buckets.tsv.gz').open('wb') as dst:
                    with gzip.GzipFile(fileobj=dst,mode='wb',mtime=0) as gz:shutil.copyfileobj(src,gz)
                tmp.rename(folder)
            except (TimeoutError,RuntimeError) as e:
                print(str(e),'; remaining targets unknown',flush=True)
                break
            finally:
                signal.alarm(0)
                elapsed=round(time.monotonic()-start,3);spent+=elapsed
                driver.append(journal,dict(event='end',attempt=attempt,wall_seconds=elapsed))
            masks[g]=m['verified']['remaining']
            print(g,'shard',shard,'remaining',masks[g],'total',round(spent,1),flush=True)
        else:continue
        break
    finish(out,seeds)
def finish(out,seeds):
    result=audit.audit(out)
    for g,names in shared.GROUPS.items():
        for name in names:
            if name in seeds:
                row=result['targets'][g][name]
                if row['status']=='conditional_exclusion':raise ValueError('seed contradicts exclusion')
                row.update(status='witness',witness=seeds[name]['witness'],seed_sha256=seeds[name]['sha256'])
    (out/'result-seeded.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Seeded audit complete',json.dumps({g:{n:r['status'] for n,r in rows.items()}
        for g,rows in result['targets'].items()}),flush=True)
if __name__=='__main__':main()
