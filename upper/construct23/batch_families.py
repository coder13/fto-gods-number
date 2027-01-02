"""Bounded local positive-only search and full-family certification."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from short_receipts import ROOT
from family_proofs import closed_rows

HERE=Path(__file__).resolve().parent
LEAN=ROOT/'lean'
BUNDLE=HERE/'families/bundle'

def main(scratch,batches,size,gaps):
    scratch.mkdir(parents=True,exist_ok=False)
    env=os.environ.copy()
    def run(args,*,cwd=ROOT,extra=None):
        subprocess.run(list(map(str,args)),cwd=cwd,env=env|dict(extra or {}),check=True)
    def lake(args):
        run(['lake','env',*args],cwd=LEAN)
    for batch in range(batches):
        rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
        files=[HERE/'wave_direct.tsv',HERE/'wave_gaps.tsv',HERE/'extend_gaps.tsv',*HERE.glob('*_hits.tsv')]
        known={tuple(map(int,l.split()[:2])) for f in files for l in f.open()}
        manifest=json.loads((BUNDLE/'manifest.json').read_text())
        counts=sorted((sum((r,int(i)) not in known for i in row[3:]),r)
                      for r,row in enumerate(rows) if str(r) not in manifest)
        ids=[r for n,r in counts if n==gaps][:size]
        if not ids:
            print('No eligible families',flush=True)
            break
        n=37
        while (HERE/f'round{n}_hits.tsv').exists(): n+=1
        print('Search round',n,'families',ids,flush=True)
        run([sys.executable,'-B',HERE/'singletons.py',*ids],
            extra={'FTO_GAPS':str(gaps),'FTO_MILLISECONDS':'15000','FTO_OUT':f'round{n}_hits.tsv'})
        if not (HERE/f'round{n}_hits.tsv').exists(): continue
        run([sys.executable,'-B',HERE/'gap_certificate.py','--custom',n,'--write'])
        lake(['lean','-j1',HERE/f'Round{n}Gaps.lean'])
        pending=[r for r in closed_rows() if str(r) not in manifest]
        if not pending: continue
        partial=scratch/f'partial{n}'
        lake([sys.executable,'-B',HERE/'family_proofs.py','--work',partial,'--out',BUNDLE,
              '--ring','--partial-only',*pending])
        repairs=scratch/f'repair{n}.tsv'
        run([sys.executable,'-B',HERE/'repair_families.py',partial,repairs,*pending],
            extra={'FTO_MILLISECONDS':'15000'})
        with (HERE/'repair_words.tsv').open('ab') as out:
            out.write(repairs.read_bytes())
        lake([sys.executable,'-B',HERE/'family_proofs.py','--work',scratch/f'checked{n}',
              '--out',BUNDLE,'--closed','--missing','--ring'])
        print('Bundle bodies',len(json.loads((BUNDLE/'manifest.json').read_text())),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('scratch',type=Path)
    p.add_argument('--batches',type=int,default=1)
    p.add_argument('--size',type=int,default=4)
    p.add_argument('--gaps',type=int,default=11)
    a=p.parse_args()
    assert a.batches>0 and a.size>0 and a.gaps>0
    main(a.scratch.resolve(),a.batches,a.size,a.gaps)
