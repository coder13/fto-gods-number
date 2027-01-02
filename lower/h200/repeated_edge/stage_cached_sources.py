"""Stage content-checked source links for selected repeated-edge pairs."""
import argparse, json, tempfile, time
from pathlib import Path
from producer import PAIRS
from source_cache import Generator, SourceCache

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--pairs',type=int,nargs='+',required=True)
    p.add_argument('--max-bytes',type=int,default=2*1024**3)
    a=p.parse_args()
    if a.output.exists() or a.max_bytes<=0 or len(set(a.pairs))!=len(a.pairs) or any(
            i not in range(len(PAIRS)) for i in a.pairs):
        p.error('fresh output, positive capacity and distinct valid pairs required')
    ids=sorted({j[0] for i in a.pairs for j in PAIRS[i][1]})
    start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        gen=Generator(Path(tmp)/'build')
        cache=SourceCache(a.cache.resolve(),gen,a.max_bytes)
        try:
            entries={i:cache.get(i) for i in ids}
            a.output.mkdir(parents=True,exist_ok=False)
            for i,(path,_) in entries.items():
                (a.output/f'g{i}.right').symlink_to(path.resolve())
            report=dict(pairs=a.pairs,fingerprint=gen.fingerprint,
                        sha256={str(i):h for i,(_,h) in entries.items()},
                        stats=cache.stats,seconds=time.perf_counter()-start)
            (a.output/'source-sha256.json').write_text(json.dumps(report,indent=2)+'\n')
            print(json.dumps(report,indent=2))
        finally:cache.close()
if __name__=='__main__':main()
