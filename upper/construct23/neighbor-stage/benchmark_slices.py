"""Serial Lean benchmark on one complete ledger. Requires Lean and Lake imports."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from global_family_verify import source
from emit_slices import emit

def sha(b): return hashlib.sha256(b).hexdigest()

def worker(scratch, name):
    src=scratch/(name+'.lean')
    start=time.perf_counter()
    p=subprocess.run(['lake','env','lean','-j1','-R',str(scratch),'-o',
                      str(scratch/(name+'.olean')),str(src)],
                     cwd=ROOT/'lean',capture_output=True,text=True)
    wall=time.perf_counter()-start
    if p.returncode or 'propext, Classical.choice, Quot.sound' not in ' '.join(p.stdout.split()):
        raise RuntimeError(p.stdout+p.stderr)
    rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(json.dumps(dict(wall_seconds=round(wall,3),olean_bytes=(scratch/(name+'.olean')).stat().st_size,
                          peak_rss_bytes=rss if sys.platform=='darwin' else rss*1024)))

def main():
    if len(sys.argv)>1 and sys.argv[1]=='--worker':
        worker(Path(sys.argv[2]),sys.argv[3]);return
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--rounds',type=int,default=3)
    a=p.parse_args()
    raw=gzip.decompress(a.ledger.read_bytes()) if a.ledger.suffix=='.gz' else a.ledger.read_bytes()
    body=bytes.fromhex(raw.splitlines()[0].decode().split()[1])
    with tempfile.TemporaryDirectory(prefix='fto-slice-bench-',dir='/private/tmp') as tmp:
        tmp=Path(tmp)
        env=dict(os.environ)
        env['LEAN_PATH']=str(tmp)+(os.pathsep+env['LEAN_PATH'] if env.get('LEAN_PATH') else '')
        subprocess.run(['lake','env','lean','-j1','-R',str(ROOT/'upper/construct23'),
                        '-o',str(tmp/'FixedBodyCriterion.olean'),
                        str(ROOT/'upper/construct23/FixedBodyCriterion.lean')],
                       cwd=ROOT/'lean',env=env,check=True,stdout=subprocess.DEVNULL)
        sources={}
        for n in (1,2,4,8):
            start=time.perf_counter()
            src=source(body,raw) if n==1 else emit(raw,n)
            name='Slice'+str(n)
            (tmp/(name+'.lean')).write_bytes(src)
            sources[n]=dict(bytes=len(src),sha256=sha(src),
                            generation_seconds=round(time.perf_counter()-start,3),runs=[])
        orders=[(1,2,4,8),(8,4,2,1),(2,8,1,4)]
        for r in range(a.rounds):
            for n in orders[r%len(orders)]:
                result=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),
                    '--worker',str(tmp),'Slice'+str(n)],env=env,capture_output=True,text=True,check=True)
                row=json.loads(result.stdout)
                sources[n]['runs'].append(row)
                print(r+1,n,row,flush=True)
        import statistics
        for v in sources.values():
            v['median_wall_seconds']=statistics.median(x['wall_seconds'] for x in v['runs'])
        report=dict(ledger=str(a.ledger),ledger_sha256=sha(raw),body=body.hex(),
                    lean='4.37.1',scope='serial kernel and olean output, prebuilt imports',
                    variants=sources)
        a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__': main()
