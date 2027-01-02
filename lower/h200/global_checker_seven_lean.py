"""Rebuild the seven frozen packed Lean certificates and the orbit wrapper."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
LEAN_DIR=ROOT/'lean'
SOURCES=ROOT/'upper/construct23/body_pilot/two-entry-seven'
WRAPPER=Path(__file__).resolve().parent/'lean'

def main(work,lean):
    start=time.monotonic()
    work.mkdir(parents=True,exist_ok=False)
    env=os.environ.copy()
    env['LEAN_PATH']=str(work)+os.pathsep+str(LEAN_DIR/'.lake/build/lib/lean')
    for n in (0,1,3,5,16,22,24):
        d=SOURCES/str(n)/'lean'
        manifest=json.loads((d/'manifest.json').read_text())
        order=[f'TwoEntryBody{n}Base']+[f'TwoEntryBody{n}Part{i}' for i in range(5)]+[f'TwoEntryBody{n}']
        if set(order)!=set(manifest):raise ValueError('module manifest')
        for name in order:
            raw=gzip.decompress((d/(name+'.lean.gz')).read_bytes())
            if hashlib.sha256(raw).hexdigest()!=manifest[name]:raise ValueError('source digest')
            (work/(name+'.lean')).write_bytes(raw)
            subprocess.run([lean,'-R',str(work),'-o',str(work/(name+'.olean')),
                            str(work/(name+'.lean'))],env=env,cwd=LEAN_DIR,check=True)
        print('checked body',n,flush=True)
    with (work/'lean-symmetry.tsv').open('w') as out:
        subprocess.run([lean,'--run',str(WRAPPER/'ExportSymmetry.lean')],
                       env=env,cwd=LEAN_DIR,stdout=out,check=True)
    subprocess.run([sys.executable,'-B',str(WRAPPER.parent/'global_checker_seven_symmetry.py'),
                    str(ROOT/'lower/h200/results/global-checker-seven-v1/provenance.tsv.gz'),
                    str(work/'lean-symmetry.tsv'),str(WRAPPER/'SevenNativeSymmetry.lean'),
                    '--check'],env=env,cwd=ROOT,check=True)
    for name in ('SevenOrbitCover','SevenNativeSymmetry','SevenNativeCover'):
        subprocess.run([lean,'-R',str(WRAPPER),'-o',str(work/(name+'.olean')),
                        str(WRAPPER/(name+'.lean'))],env=env,cwd=LEAN_DIR,check=True)
    print('seconds',round(time.monotonic()-start,3),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path,help='new directory for source and compiled modules')
    p.add_argument('--lean',default='lean')
    a=p.parse_args();main(a.work.resolve(),a.lean)
