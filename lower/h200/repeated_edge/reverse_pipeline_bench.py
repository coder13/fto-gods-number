"""Measure explicit vs inverse physical replay in the same frozen export pipeline."""
import argparse,gzip,hashlib,json,tarfile,tempfile,time
from pathlib import Path
import benchmark as B
from dual_replay import DualVerifier
from replay_bench import fast
from chunk_play import play_chunks,gather
from model import play,solved,moves
from random import Random

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--rounds',type=int,default=3)
    a=p.parse_args()
    if a.output.exists() or a.rounds<1:p.error('fresh output and positive rounds required')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);pairs=(0,1,38)
        with tarfile.open(a.archive) as tar:
            for pair in pairs:
                folder=d/f'input-{pair}';folder.mkdir()
                for bank in range(2):
                    suffix=f'serial/pair-{pair:02}/bank{bank}.hits'
                    matches=[m for m in tar.getmembers() if m.name.lstrip('./').endswith(suffix)]
                    if len(matches)!=1:raise ValueError(suffix)
                    (folder/f'bank{bank}.hits').write_bytes(tar.extractfile(matches[0]).read())
        with gzip.open(B.ROOT/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz','rt') as f:
            initial={bytes.fromhex(l.split('\t')[1]) for l in f}
        rng=Random(20270101)
        for n in range(24):
            for _ in range(32):
                path=[rng.randrange(16) for _ in range(n)]
                if play_chunks(solved,path)!=play(solved,path):
                    raise ValueError('chunk composition')
        gather.cache_clear()
        setup={};verifiers={}
        try:
            for mode,k,rev in [('scalar',None,False),('chunk3',3,False),('reverse3',3,True)]:
                t=time.perf_counter();verifiers[mode]=DualVerifier(k,reverse_physical=rev)
                setup[mode]=time.perf_counter()-t
            reference=None;runs=[]
            for cycle in range(a.rounds):
                for mode in (('both','reverse','scalar') if cycle%2==0 else ('scalar','reverse','both')):
                    verifier=verifiers[{'both':'chunk3','reverse':'reverse3','scalar':'scalar'}[mode]]
                    gather.cache_clear()
                    t=time.perf_counter();baseline=set(initial);union=set();digests=[];reports=[]
                    for pair in pairs:
                        out=d/f'{cycle}-{mode}-{pair}';out.mkdir()
                        hits=[d/f'input-{pair}'/f'bank{j}.hits' for j in range(2)]
                        if verifier.stream.closed:verifier.reset()
                        with fast(True):
                            keys,report=B.verify_pair(pair,out,hits,baseline,dual=verifier,
                                                     chunk_play=mode!='scalar')
                        union.update(keys)
                        with gzip.open(out/'verified.tsv.gz','rb') as f:
                            digests.append(hashlib.sha256(f.read()).hexdigest())
                        reports.append(dict(pair=pair,**report))
                    signature=(hashlib.sha256(b''.join(sorted(union))).hexdigest(),digests)
                    if reference is None:reference=signature
                    elif reference!=signature:raise ValueError('different verified outputs')
                    runs.append(dict(round=cycle,mode=mode,seconds=time.perf_counter()-t,
                                     unique=len(union),pairs=reports,union_sha256=signature[0]))
        finally:
            for v in verifiers.values():v.close()
    result=dict(scope='Frozen three-pair reconstruction, dual replay, export and raw-key union. '
                      'Excludes source generation and GPU. Setup includes compile and table generation.',
                archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),setup=setup,runs=runs)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(dict(setup=setup,runs=[{k:r[k] for k in ('mode','seconds','unique')} for r in runs]),indent=2))
if __name__=='__main__':main()
