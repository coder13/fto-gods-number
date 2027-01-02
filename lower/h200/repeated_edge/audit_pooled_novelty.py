"""Check a small canonical candidate set against raw historical inventories."""
import argparse,csv,gzip,hashlib,json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import group_actions,step

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidates',type=Path);p.add_argument('original',type=Path)
    p.add_argument('--prior',type=Path,action='append',default=[]);a=p.parse_args()
    with gzip.open(a.candidates,'rt') as f:xs={bytes.fromhex(l.split()[0]) for l in f}
    orbit={step(x,p).translate(c+bytes(196)):x for x in xs for p,c in group_actions()}
    hits=set();n=0
    for i in range(48):
        with gzip.open(a.original/f'pair-{i:02}'/'verified.tsv.gz','rt') as f:
            for row in csv.DictReader(f,delimiter='\t'):
                x=bytes.fromhex(row['position']);n+=1
                if x in orbit:hits.add(orbit[x])
    original_overlap=len(hits);priors={}
    for pth in a.prior:
        matched=set()
        with gzip.open(pth,'rt') as f:
            for l in f:
                x=bytes.fromhex(l.split()[0])
                if x in orbit:matched.add(orbit[x])
        priors[str(pth)]=len(matched);hits.update(matched)
    print(json.dumps(dict(candidates=len(xs),original_rows=n,original_overlap=original_overlap,
                          prior_overlaps=priors,union_overlap=len(hits),novel=len(xs-hits),
                          scope='Full symmetry orbit against supplied raw original and prior files only.'),indent=2))
if __name__=='__main__':main()
