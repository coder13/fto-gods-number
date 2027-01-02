"""Compare full frozen pair replay/export with a native dual-check batch."""
import argparse, gzip, hashlib, json, tarfile, tempfile, time
from pathlib import Path
import benchmark as B
from dual_replay import DualVerifier
from replay_bench import fast

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--rounds',type=int,default=2)
    a=p.parse_args()
    if a.rounds<1 or a.output.exists():p.error('fresh output and positive rounds required')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);start=time.perf_counter()
        verifier=DualVerifier()
        setup=time.perf_counter()-start
        pairs=(0,1,38)
        # Only read the six named hit streams from the archive.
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
        reference=None;runs=[]
        for cycle in range(a.rounds):
            variants=('python','python-fast','native','native-fast')
            for mode in (variants if cycle%2==0 else reversed(variants)):
                t=time.perf_counter();baseline=set(initial);union=set();reports=[];digests=[]
                for pair in pairs:
                    out=d/f'{cycle}-{mode}-{pair}';out.mkdir()
                    hits=[d/f'input-{pair}'/f'bank{j}.hits' for j in range(2)]
                    q=time.perf_counter()
                    if mode.startswith('native'):
                        if verifier.stream.closed:verifier.reset()
                        with fast(mode.endswith('fast')):
                            keys,report=B.verify_pair(pair,out,hits,baseline,dual=verifier)
                    else:
                        with fast(mode.endswith('fast')):
                            keys,report=B.verify_pair(pair,out,hits,baseline)
                    union.update(keys)
                    with gzip.open(out/'verified.tsv.gz','rb') as f:digests.append(hashlib.sha256(f.read()).hexdigest())
                    reports.append(dict(pair=pair,seconds=time.perf_counter()-q,positions=len(keys)))
                signature=(hashlib.sha256(b''.join(sorted(union))).hexdigest(),digests)
                if reference is None:reference=signature
                elif signature!=reference:raise ValueError('output mismatch')
                runs.append(dict(round=cycle,mode=mode,seconds=time.perf_counter()-t,
                                 unique=len(union),pairs=reports,union_sha256=signature[0]))
        result=dict(scope='Frozen hit streams through reconstruction, dual checks, export and raw-key union. '
                          'Native mode defers dual checks until pair end. Source generation and GPU excluded.',
                    native_setup_seconds=setup,archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
                    runs=runs)
        verifier.close()
        a.output.write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps([{k:r[k] for k in ('mode','seconds','unique')} for r in runs],indent=2))
if __name__=='__main__':main()
