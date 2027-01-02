"""Build a deterministic three-column source from witness ledgers."""
import argparse,gzip
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--base-state-first',action='store_true')
    p.add_argument('--sort',action='store_true');p.add_argument('--limit',type=int);p.add_argument('--update',type=Path,action='append',default=[])
    a=p.parse_args();d={}
    with gzip.open(a.base,'rt') as f:
        for i,l in enumerate(f):
            if a.limit is not None and i>=a.limit:break
            fields=l.rstrip('\n').split('\t')
            x,w=fields[:2] if a.base_state_first else fields[1:3]
            d[x]=w
    for pth in a.update:
        with gzip.open(pth,'rt') as f:
            for l in f:
                x,w,*_=l.rstrip('\n').split('\t')
                if x not in d or len(w)<len(d[x]):d[x]=w
    with gzip.open(a.output,'wt') as f:
        for i,(x,w) in enumerate(sorted(d.items()) if a.sort else d.items()):f.write(f'{i}\t{x}\t{w}\n')
if __name__=='__main__':main()
