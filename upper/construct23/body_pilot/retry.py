"""Retry only unresolved states after the complete first pass."""
from pathlib import Path
import json
import subprocess
import sys
import time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def read(p):return dict(l.split() for l in p.read_text().splitlines())
def main(folder):
    targets=read(folder/'targets.tsv')
    attempted={l.split()[0] for l in (folder/'run.log').read_text().splitlines()}
    assert attempted==read(folder/'pending.tsv').keys(), 'first pass incomplete'
    words=read(folder/'reused.tsv')|read(folder/'words.tsv')
    times={}
    for ms,name in ((15000,'retry15'),(90000,'retry90')):
        missing=targets.keys()-words.keys()
        if not missing:break
        inp=folder/(name+'-targets.tsv')
        inp.write_text(''.join(f'{k}\t{v}\n' for k,v in targets.items() if k in missing))
        start=time.monotonic()
        with (folder/(name+'.log')).open('w') as out, (folder/(name+'.err')).open('w') as err:
            subprocess.run([sys.executable,'-B',str(HERE.parent/'residual23/direct.py'),
                str(folder/(name+'.tsv')),'--tables',str(ROOT/'data/upper/local-tables'),
                '--ms',str(ms),'--targets',str(inp)],stdout=out,stderr=err,check=True)
        times[name]=round(time.monotonic()-start,3)
        found=read(folder/(name+'.tsv'))
        assert found.keys()<=missing
        words.update(found)
        print(name,'found',len(found),'remaining',len(targets)-len(words),flush=True)
    (folder/'retry-timing.json').write_text(json.dumps(times,indent=2)+'\n')
    (folder/'unresolved.tsv').write_text(''.join(f'{k}\t{v}\n' for k,v in targets.items() if k not in words))
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
