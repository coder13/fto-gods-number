"""Alternating resumable, locally capped shared-body boundary decisions."""
from pathlib import Path
from hashlib import sha256
import argparse,fcntl,gzip,json,os,shutil,signal,time
import shared,audit
N=shared.N
SHARDS=16
CAP=21600
def append(path,row):
    with path.open('a') as f:
        f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--scratch',type=Path,required=True)
    p.add_argument('--model',type=Path,required=True)
    p.add_argument('--cap',type=int,default=CAP)
    a=p.parse_args();out=a.out.resolve();scratch=a.scratch.resolve();model=a.model.resolve()
    if not 1<=a.cap<=CAP:raise ValueError('cap must be at most six hours')
    out.mkdir(parents=True,exist_ok=True);scratch.mkdir(parents=True,exist_ok=True)
    lock=(out/'lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if shared.digest(model)!=shared.MODEL_SHA:raise ValueError('model')
    plan=dict(base=8,a=2,b=3,threads=8,shards=SHARDS,cap_seconds=a.cap,
        model=shared.MODEL_SHA,source={n:shared.digest(shared.HERE/n) for n in
            ('multi.cpp','shared.py','driver.py','audit.py')},
        cases={g:{p.name:shared.digest(p) for p in shared.cases(g)} for g in shared.GROUPS})
    pp=out/'plan.json'
    if pp.exists():
        if json.loads(pp.read_text())!=plan:raise ValueError('plan changed')
    else:pp.write_text(json.dumps(plan,indent=2)+'\n')
    journal=out/'journal.jsonl'
    events=[json.loads(l) for l in journal.read_text().splitlines()] if journal.exists() else []
    if len(events)%2:raise ValueError('unfinished attempt; account for its elapsed time before resuming')
    for i in range(0,len(events),2):
        if events[i]['event']!='start' or events[i+1]['event']!='end' or events[i]['attempt']!=events[i+1]['attempt']:
            raise ValueError('journal order')
    spent=sum(e['wall_seconds'] for e in events if e['event']=='end')
    masks={g:7 for g in shared.GROUPS}
    for shard in range(SHARDS):
        first=shard*(N//SHARDS)+min(shard,N%SHARDS)
        count=N//SHARDS+(shard<N%SHARDS)
        for g in shared.GROUPS:
            if not masks[g]:continue
            folder=out/g/f'shard-{shard:02d}'
            if folder.exists():
                m=json.loads((folder/'receipt.json').read_text())
                if m['config']!=[8,2,3,8,'normal',first,count,1,masks[g]]:raise ValueError('shard plan')
            else:
                left=int(a.cap-spent)
                if left<15:
                    print('Wall cap reached; unresolved targets unknown',flush=True);return
                attempt=f'{g}-{shard:02d}-{time.time_ns()}'
                work=scratch/attempt
                append(journal,dict(event='start',attempt=attempt,utc=time.time()))
                start=time.monotonic()
                def alarm(*_):raise TimeoutError('combined wall cap')
                signal.signal(signal.SIGALRM,alarm);signal.alarm(left)
                try:
                    m=shared.run(g,work,model,first,count,1,8,2,3,8,left,'normal',masks[g])
                    if m['exit']!=0:raise RuntimeError('native incomplete')
                    folder.parent.mkdir(exist_ok=True)
                    tmp=folder.with_name(folder.name+'.pending')
                    tmp.mkdir()
                    for n in ('receipt.json','run.log','run.err'):shutil.copyfile(work/n,tmp/n)
                    with (work/'buckets.tsv').open('rb') as src,(tmp/'buckets.tsv.gz').open('wb') as dst:
                        with gzip.GzipFile(fileobj=dst,mode='wb',mtime=0) as gz:shutil.copyfileobj(src,gz)
                    tmp.rename(folder)
                finally:
                    signal.alarm(0)
                    elapsed=round(time.monotonic()-start,3);spent+=elapsed
                    append(journal,dict(event='end',attempt=attempt,wall_seconds=elapsed))
                print(g,'shard',shard,'remaining',m['verified']['remaining'],
                    'wall',elapsed,'total',round(spent,1),flush=True)
            masks[g]=m['verified']['remaining']
            if not masks[g]:print(g,'all witnesses',flush=True)
    result=audit.audit(out)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Finished audit',json.dumps(result),flush=True)
if __name__=='__main__':main()
