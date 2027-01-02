"""Measure parallel dual-model replay on identical grouped CPU receipts."""
import argparse,gzip,hashlib,json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

def verify(task):
    import benchmark as B
    from replay_bench import fast
    pair,src,dst=task
    dst.mkdir(parents=True)
    with fast(True):
        keys,metrics=B.verify_pair(pair,dst,[src/f'group-{i}.hits' for i in range(2)],set())
    with gzip.open(dst/'verified.tsv.gz','rb') as f: digest=hashlib.sha256(f.read()).hexdigest()
    return pair,keys,digest,metrics['mask_sha256']

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--workers',type=int,nargs='+',default=[1,2,4])
    p.add_argument('--rounds',type=int,default=2)
    a=p.parse_args();assert a.rounds>0 and all(1<=w<=8 for w in a.workers)
    a.output.mkdir(parents=True,exist_ok=False)
    pairs=sorted(int(p.name.split('-')[1]) for p in a.input.glob('pair-*'))
    assert pairs
    reference=None;runs=[]
    for r in range(a.rounds):
        for workers in (a.workers if r%2==0 else a.workers[::-1]):
            root=a.output/f'round-{r}-workers-{workers}'
            tasks=[(i,a.input/f'pair-{i:02}',root/f'pair-{i:02}') for i in pairs]
            start=time.perf_counter()
            if workers==1:results=list(map(verify,tasks))
            else:
                with ProcessPoolExecutor(max_workers=workers) as pool:results=list(pool.map(verify,tasks,chunksize=1))
            union=set();details={}
            for i,keys,digest,masks in results:
                union.update(keys);details[i]=(digest,masks)
            signature=(details,hashlib.sha256(b''.join(sorted(union))).hexdigest())
            if reference is None:reference=signature
            else:assert signature==reference
            runs.append(dict(round=r,workers=workers,seconds=time.perf_counter()-start,
                             raw_union=len(union),union_sha256=signature[1]))
    report=dict(pairs=len(pairs),runs=runs,scope='CPU replay, export, process startup and union dedup. Same receipts and dual-model checks in every mode; search and generation excluded.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
