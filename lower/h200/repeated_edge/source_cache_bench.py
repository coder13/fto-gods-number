"""Measure cross-batch source reuse on a fixed, high-reuse schedule."""
import argparse, hashlib, json, shutil, tempfile, time
from pathlib import Path
from source_cache import Generator, SourceCache, sha
from producer import PAIRS, HERE

PAIRS_TEST=(2,14,18,19,27,32,33,36,39,44,47)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    groups=[[j[0] for j in PAIRS[i][1]] for i in PAIRS_TEST]
    pins=json.loads((HERE/'source-plan-v2.json').read_text())['sha256']
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);start=time.perf_counter()
        gen=Generator(d/'build')
        cache=SourceCache(d/'cache',gen)
        build_s=time.perf_counter()-start
        t=time.perf_counter();gen.warm();startup_s=time.perf_counter()-t
        expected={};requests=[]
        try:
            t=time.perf_counter()
            for group in groups:
                paths=gen.request(group)
                for idx,path in zip(group,paths,strict=True):
                    digest=sha(path)
                    if idx in expected and expected[idx]!=digest:raise ValueError('unstable generator')
                    if str(idx) in pins and pins[str(idx)]!=digest:raise ValueError('pinned digest')
                    expected[idx]=digest
                    path.unlink()
            cold=time.perf_counter()-t
            t=time.perf_counter()
            for group in groups:
                for idx in group:
                    path,digest=cache.get(idx)
                    if digest!=expected[idx]:raise ValueError('cache disagreement')
            cached=time.perf_counter()-t
            first_stats=cache.stats.copy()
            t=time.perf_counter()
            ids=sorted(expected)
            for idx,path in zip(ids,gen.request(ids),strict=True):
                if sha(path)!=expected[idx]:raise ValueError('grouped digest')
                path.unlink()
            grouped=time.perf_counter()-t
            # Validate disk-backed cache on a fresh reader without starting a generator.
            class Reader:
                fingerprint=gen.fingerprint
                def start(self,p):pass
                def close(self):pass
                def request(self,ids):raise ValueError('unexpected cache miss')
            reader=SourceCache(d/'cache',Reader())
            t=time.perf_counter()
            try:
                for idx in sorted(expected):
                    path,digest=reader.get(idx)
                    if digest!=expected[idx]:raise ValueError('reopen digest')
                reopen=time.perf_counter()-t
                idx=min(expected);path,_=reader.get(idx)
                with path.open('r+b') as f:
                    old=f.read(1);f.seek(0);f.write(bytes([old[0]^1]))
                try:reader.get(idx)
                except ValueError:corruption_rejected=True
                else:raise ValueError('corruption accepted')
            finally:reader.close()
            # Separately compare against an independently pinned v2 source.
            path=gen.request([223564])[0]
            if sha(path)!=pins['223564']:raise ValueError('v2 pinned control')
            path.unlink()
        finally:cache.close()
    allgroups=[[j[0] for j in row[1]] for row in PAIRS]
    result=dict(scope='CPU source generation and SHA only. Persistent generator in both modes. '
                      'Per-pair regeneration vs local cross-batch cache. No scan or new coverage.',
        pairs=list(PAIRS_TEST),source_jobs=sum(map(len,groups)),unique_sources=len(expected),
        build_s=build_s,generator_startup_s=startup_s,per_pair_s=cold,cached_s=cached,
        grouped_unique_s=grouped,cache_reopen_s=reopen,
        cache_stats=first_stats,corruption_rejected=corruption_rejected,
        pinned_control=223564,source_sha256=expected,
        full_schedule=dict(pairs=len(allgroups),jobs=sum(map(len,allgroups)),
                           unique_sources=len({i for g in allgroups for i in g})),
        fingerprint=gen.fingerprint)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
