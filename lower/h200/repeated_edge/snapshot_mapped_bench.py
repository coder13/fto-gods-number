"""Compare checked frontier startup with fresh mapped generation locally."""
import argparse
import json
from pathlib import Path
import statistics
import tempfile
from time import perf_counter

from producer import PAIRS, BY_ID
from source_cache import Generator, sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    ids=tuple(sorted({job[0] for row in PAIRS for job in row[1]}))
    pins=json.loads(Path(__file__).with_name('source-plan-v2.json').read_text())['sha256']
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);snap=d/'frontier.bin'
        fresh=Generator(d/'fresh',mapped=True)
        cached=Generator(d/'cached',mapped=True,snapshot=snap)
        t=perf_counter();info=cached.create_snapshot();build_s=perf_counter()-t
        reference=None;runs=[]
        try:
            for mode in ('fresh','snapshot','snapshot','fresh'):
                g=fresh if mode=='fresh' else cached
                g.start(d/(mode+'-out'))
                t=perf_counter();g.warm();startup=perf_counter()-t
                # The first two runs cover every frozen source.
                selected=ids
                t=perf_counter();paths=g.request(selected);request=perf_counter()-t
                hashes={str(i):sha(path) for i,path in zip(selected,paths,strict=True)}
                if any(str(i) in pins and hashes[str(i)]!=pins[str(i)] for i in selected):
                    raise ValueError('pinned hash')
                if reference is None:reference=hashes
                elif any(reference[k]!=v for k,v in hashes.items()):
                    raise ValueError('fresh/snapshot mismatch')
                runs.append(dict(mode=mode,source_count=len(selected),startup_s=startup,
                                 request_s=request,hashes=hashes))
                g.close()
                for path in paths:path.unlink()
            # A corrupt metadata digest must fail before starting the generator.
            meta=snap.with_suffix('.bin.json');saved=meta.read_text()
            bad=json.loads(saved);bad['sha256']='0'*64;meta.write_text(json.dumps(bad))
            cached.start(d/'bad')
            try:cached.warm()
            except ValueError:pass
            else:raise ValueError('bad digest accepted')
            finally:cached.close();meta.write_text(saved)
        finally:
            fresh.close();cached.close()
        result=dict(sources=len(ids),bytes_per_full_request=sum(8*BY_ID[i]['count'] for i in ids),
            snapshot_bytes=info['size'],snapshot_build_s=build_s,runs=runs,
            scope='CPU only. Startup includes snapshot hash check. Request excludes output hashing. '
                  'All four runs cover every frozen source. '
                  'Snapshot creation and compilation are separate costs.')
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='runs'},indent=2))
    for r in runs:print(r['mode'],r['source_count'],round(r['startup_s'],3),round(r['request_s'],3))


if __name__=='__main__':main()
