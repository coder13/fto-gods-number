"""Measure opt-in mapped source generation through the production cache adapter."""
import argparse,json,tempfile,time,sys
from pathlib import Path
from source_cache import Generator,sha,HERE
from producer import PAIRS,BY_ID

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('--rounds',type=int,default=2)
    p.add_argument('--all-sources',action='store_true',help='Use all sources from the frozen 48 pairs')
    a=p.parse_args()
    if a.output.exists() or not 1<=a.rounds<=5:p.error('fresh output and 1–5 rounds required')
    ids=tuple(sorted({j[0] for row in PAIRS for j in row[1]})) if a.all_sources else (223564,341135)
    pins=json.loads((HERE/'source-plan-v2.json').read_text())['sha256']
    runs=[];builds={};reference=None
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);gens={}
        for mapped in (False,True):
            t=time.perf_counter()
            gens[mapped]=Generator(d/str(mapped),mapped=mapped)
            builds[str(mapped)]=time.perf_counter()-t
        for r in range(a.rounds):
            for mapped in ((False,True) if r%2==0 else (True,False)):
                g=gens[mapped];g.start(d/f'g{mapped}')
                try:
                    t=time.perf_counter();g.warm();startup=time.perf_counter()-t
                    times=[]
                    for _ in range(2):
                        t=time.perf_counter();paths=g.request(ids);times.append(time.perf_counter()-t)
                        hashes=[sha(x) for x in paths]
                        if any(str(i) in pins and pins[str(i)]!=h for i,h in zip(ids,hashes,strict=True)):
                            raise ValueError('pinned source mismatch')
                        if reference is None:reference=hashes
                        elif reference!=hashes:raise ValueError('source differential mismatch')
                        if a.all_sources:
                            for path in paths:path.unlink()
                    runs.append(dict(round=r,mapped=mapped,startup_s=startup,request_s=times,
                                     fingerprint=g.fingerprint))
                finally:g.close()
    result=dict(scope='CPU generation through production adapter, two pinned sources. '
                'Each request rewrites the same files; SHA checks are outside request time. '
                'No GPU or novel coverage measured.',ids=ids,bytes_per_request=sum(8*BY_ID[i]['count'] for i in ids),
                hashes=reference,builds=builds,runs=runs)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
