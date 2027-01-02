"""Bounded full-site conjugate-intersection probe; not a global coverage proof."""
import json
from pathlib import Path
import subprocess
import tempfile
import time
from model import moves

def main():
    start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'probe'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        data='\n'.join(' '.join(map(str,m)) for m in moves)
        result=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=180)
    rows=[]
    for line in result.stdout.splitlines():
        parts=line.split()
        hist={int(x.split(':')[0]):int(x.split(':')[1]) for x in parts[5:]}
        depth,n=int(parts[1]),int(parts[3])
        if sum(hist.values())!=n: raise ValueError(line)
        rows.append(dict(depth=depth,samples=n,histogram=hist))
    if rows[0]['histogram']!={933120:1} or rows[1]['histogram']!={108:8}:
        raise ValueError('identity or one-turn control failed')
    print(json.dumps(dict(rows=rows,seconds=time.perf_counter()-start,
       scope='Exact intersections for all middle elements through depth two; seeded samples at depths three to five. Labelled full-site actions only.'),indent=2))
if __name__=='__main__': main()
