"""Run the full boundary1 21-turn decision in resumable native shards."""
from pathlib import Path
from hashlib import sha256
from tempfile import gettempdir
import argparse,fcntl,gzip,json,os,signal,subprocess,sys,time
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
N=416888
SHARDS=16
CAP=21600
CASE=HERE/'case.tsv'
SCRATCH=Path(gettempdir())/('fto-boundary1-decision-'+sha256(CASE.read_bytes()).hexdigest()[:12])
EXPECTED=json.loads((HERE/'sample-receipt.json').read_text())

def execute(cmd,log,seconds):
    with log.open('ab') as f:
        p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=p.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGTERM)
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
            raise RuntimeError('wall cap reached; unfinished shard remains unknown')
    if code:raise RuntimeError(f'command failed ({code}); see {log}')

def main():
    SCRATCH.mkdir(exist_ok=True)
    lock=(SCRATCH/'lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    archive=HERE/'shards';archive.mkdir(exist_ok=True)
    start=time.monotonic()
    prior=sum(json.loads(p.read_text())['wall_seconds'] for p in archive.glob('*/timing.json'))
    driver=SCRATCH/'driver.log'
    tool=['python3','-B',str(H200/'single_target.py')]
    roots=[]
    for i in range(SHARDS):
        out=SCRATCH/f'shard-{i:02d}';roots.append(out)
        saved=archive/f'{i:02d}'
        count=N//SHARDS+(i<N%SHARDS)
        first=i*(N//SHARDS)+min(i,N%SHARDS)
        if (saved/'timing.json').exists():
            if not (out/'receipt.json').exists():raise RuntimeError(f'missing saved native shard {i}')
            execute(tool+['verify',str(out)],driver,max(1,CAP-prior-(time.monotonic()-start)))
        else:
            if out.exists():
                # Preserve an interrupted run before retrying it.
                out.rename(SCRATCH/f'incomplete-{i:02d}-{time.time_ns()}')
            remaining=CAP-prior-(time.monotonic()-start)
            if remaining<=0:raise RuntimeError('wall cap reached')
            t=time.monotonic()
            execute(tool+['run',str(CASE),'--out',str(out),'--base','8','--left','2',
                '--right','3','--threads','2','--first',str(first),'--count',str(count)],
                driver,remaining)
            receipt=json.loads((out/'receipt.json').read_text())
            assert receipt['source']==EXPECTED['source']
            assert receipt['config']==[8,2,3,2,'normal',first,count,1]
            saved.mkdir(exist_ok=True)
            for n in ('receipt.json','run.log','run.err','run.exit'):
                (saved/n).write_bytes((out/n).read_bytes())
            (saved/'buckets.tsv.gz').write_bytes(gzip.compress((out/'buckets.tsv').read_bytes(),mtime=0))
            (saved/'timing.json').write_text(json.dumps(dict(wall_seconds=round(time.monotonic()-t,3)),indent=2)+'\n')
        receipt=json.loads((out/'receipt.json').read_text())
        assert receipt['source']==EXPECTED['source']
        if receipt['result']['status']=='witness':
            (HERE/'decision.json').write_text(json.dumps(dict(status='witness',shard=i,
                result=receipt['result'],scope='boundary1 <=21'),indent=2)+'\n')
            print('Witness found in shard',i,flush=True)
            return
        assert receipt['result']['status']=='partial'
        print(f'completed shard {i+1}/{SHARDS}',flush=True)
    remaining=CAP-prior-(time.monotonic()-start)
    if remaining<=0:raise RuntimeError('wall cap reached before merge')
    merge=SCRATCH/'merge.json'
    execute(tool+['merge',*map(str,roots)],merge,remaining)
    result=json.loads(merge.read_text().splitlines()[-1])
    assert result['status']=='conditional_exclusion' and result['completed']==N and result['depth']==21
    (HERE/'decision.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Complete conditional exclusion',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute',action='store_true',required=True)
    p.parse_args()
    main()
