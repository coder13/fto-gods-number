"""Measure costed one- and two-turn bridges between verified scramble cuts."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import json
from pathlib import Path
from time import perf_counter

from global_checker_body_sym_recombine import load_bank
from global_checker_region_ingest import Region
from model import play, require


def cuts(roots, suffix_keys):
    prefixes={}
    suffixes=defaultdict(list)
    for key,(_,_,goal,f) in roots.items():
        x=goal
        for i in range(len(f)+1):
            candidate=(i,key)
            if x not in prefixes or candidate<prefixes[x]:prefixes[x]=candidate
            if key in suffix_keys:
                suffixes[x[24:]].append((len(f)-i,key,i))
            if i<len(f):x=play(x,(f[i],))
    for body in suffixes:suffixes[body].sort()
    return prefixes,suffixes


def scan(region,folder,banks,depth):
    start=perf_counter()
    roots,keys,hashes=load_bank(region,folder,banks)
    prefixes,suffixes=cuts(roots,keys)
    lengths={b:[r[0] for r in rows] for b,rows in suffixes.items()}
    probes=[0]*(depth+1);pairs=[0]*(depth+1)
    def visit(x,n,d):
        probes[d]+=1
        ls=lengths.get(x[24:])
        if ls is not None:pairs[d]+=bisect_right(ls,23-n-d)
        if d<depth and n+d<23:
            for m in range(16):visit(play(x,(m,)),n,d+1)
    for x,(n,_) in prefixes.items():
        if n<=23:visit(x,n,0)
    return dict(prefixes=len(prefixes),suffix_bodies=len(suffixes),
                suffix_sources=len(keys),bank_sha256=hashes,probes=probes,
                affordable_pairs=pairs,seconds=perf_counter()-start,
                scope='Raw body matches only; no symmetry alignment or new witness credit.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('source',type=Path)
    p.add_argument('--bank',type=Path,action='append',default=[])
    p.add_argument('--depth',type=int,default=2);p.add_argument('--output',type=Path)
    a=p.parse_args();require(0<=a.depth<=2,'bounded depth')
    result=scan(Region(a.region),a.source,a.bank,a.depth)
    out=json.dumps(result,indent=2)+'\n'
    if a.output:a.output.write_text(out)
    print(out,end='')


if __name__=='__main__':main()
