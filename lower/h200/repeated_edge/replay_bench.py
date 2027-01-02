"""Local paired replay benchmark on frozen v2 receipts. No GPU or network."""
import argparse, contextlib, csv, gzip, hashlib, json, operator, shutil, sys, tarfile, tempfile, time
from functools import lru_cache
from pathlib import Path
import benchmark as B
import model

@lru_cache(4096)
def getter(p):
    return operator.itemgetter(*p)

def fast_step(s,p):
    return bytes(getter(p)(s))

@contextlib.contextmanager
def fast(enabled):
    old_model,old_producer=model.step,B.R.step
    if enabled:model.step=B.R.step=fast_step
    try:yield
    finally:model.step,B.R.step=old_model,old_producer

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--rounds',type=int,default=3)
    a=p.parse_args()
    if a.rounds<1: p.error('positive rounds required')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with tarfile.open(a.archive) as t:t.extractall(root,filter='data')
        ref=json.loads((root/'report.json').read_text())
        pairs=ref['pairs']; runs=[]
        for cycle in range(a.rounds):
            for optimized in ([False,True] if cycle%2==0 else [True,False]):
                base_path=B.ROOT/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz'
                with gzip.open(base_path,'rt') as f:base={bytes.fromhex(l.split('\t')[1]) for l in f}
                t=time.perf_counter();details=[]
                with fast(optimized):
                    for pair in pairs:
                        src=root/'serial'/f'pair-{pair:02}'
                        d=root/'work'/f'pair-{pair:02}';d.mkdir(parents=True,exist_ok=True)
                        _,r=B.verify_pair(pair,d,[src/'bank0.hits',src/'bank1.hits'],base)
                        with gzip.open(d/'verified.tsv.gz','rb') as f:actual=f.read()
                        with gzip.open(src/'verified.tsv.gz','rb') as f:expected=f.read()
                        if actual!=expected:raise ValueError('witness export differs')
                        if r['mask_sha256']!=ref['modes']['serial']['pairs'][str(pair)]['mask_sha256']:
                            raise ValueError('mask mismatch')
                        details.append(dict(pair=pair,replay_s=r['replay_s'],export_dedup_s=r['export_dedup_s']))
                runs.append(dict(round=cycle,variant='itemgetter' if optimized else 'original',
                                 seconds=time.perf_counter()-t,details=details))
        result=dict(scope='Local replay, dual-model checks, exports, dedup and byte comparison on frozen full-list receipts',
                    archive_sha256=B.R.sha(a.archive),runs=runs)
        a.output.write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps([{k:r[k] for k in ('round','variant','seconds')} for r in runs],indent=2))

if __name__=='__main__':main()
