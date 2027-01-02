"""Produce positive targets by bridging two verified scramble cuts."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import gzip
import json
from operator import itemgetter
from pathlib import Path
from time import perf_counter

from extend23 import check
from global_checker_body_recombine import digest
from global_checker_body_sym_recombine import load_bank
from global_checker_region_ingest import Region
from global_checker_region_neighbors_audit import read_solutions
from model import identity, play, require, undo


def setup(roots, suffix_keys):
    prefixes={};suffixes=defaultdict(list);maps={}
    for key,(_,_,goal,f) in roots.items():
        x=goal
        for i in range(len(f)+1):
            candidate=(i,key)
            if x not in prefixes or candidate<prefixes[x]:prefixes[x]=candidate
            if key in suffix_keys:
                suffix=f[i:]
                if suffix not in maps:maps[suffix]=itemgetter(*play(identity,suffix)[:24])
                suffixes[x[24:]].append((len(suffix),key,i,maps[suffix]))
            if i<len(f):x=play(x,(f[i],))
    for rows in suffixes.values():rows.sort(key=lambda r:r[:3])
    return prefixes,suffixes


def expand(region,folder,banks,out,depth):
    require(not out.exists() and 0<=depth<=2,'bounded fresh output')
    start=perf_counter()
    roots,keys,hashes=load_bank(region,folder,banks)
    prefixes,suffixes=setup(roots,keys)
    lengths={b:[r[0] for r in rows] for b,rows in suffixes.items()}
    known={s for s,_,_,_ in roots.values() if s[24:]==region.bodies[6576]}
    best={};probes=[0]*(depth+1);pairs=[0]*(depth+1)
    def visit(x,n,pk,bridge):
        d=len(bridge);probes[d]+=1
        rows=suffixes.get(x[24:])
        if rows:
            count=bisect_right(lengths[x[24:]],23-n-d)
            pairs[d]+=count
            for rem,sk,i,get in rows[:count]:
                corner=bytes(get(x))
                s=corner+region.bodies[6576]
                if s in known:continue
                candidate=(n+d+rem,pk,n,bridge,sk,i)
                if s not in best or candidate<best[s]:best[s]=candidate
        if d<depth and n+d<23:
            for m in range(16):visit(play(x,(m,)),n,pk,bridge+(m,))
    for x,(n,pk) in prefixes.items():
        if n<=23:visit(x,n,pk,())
    out.mkdir(parents=True)
    rows=[];proof=[]
    for s,(_,pk,n,u,sk,i) in sorted(best.items()):
        _,_,goal,pf=roots[pk];sf=roots[sk][3]
        f=pf[:n]+u+sf[i:]
        require(len(f)<=23 and play(goal,f)==s,'bridge replay')
        region.locate(s)
        w=tuple(undo(f));check(s,w);key=digest(s)
        rows.append('\t'.join((key,s.hex(),''.join(format(m,'x') for m in w)))+'\n')
        proof.append('\t'.join((key,pk,str(n),''.join(format(m,'x') for m in u),
                                sk,str(i)))+'\n')
    raw=''.join(rows).encode();prov=''.join(proof).encode()
    (out/'witnesses.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    (out/'provenance.tsv.gz').write_bytes(gzip.compress(prov,mtime=0))
    report=dict(depth=depth,source_count=len(roots),suffix_sources=len(keys),
                source_sha256=digest(gzip.decompress((folder/'witnesses.tsv.gz').read_bytes())),
                bank_sha256=hashes,probes=probes,affordable_pairs=pairs,
                known_body=len(known),new_targets=len(best),unknown_body=11520-len(known)-len(best),
                witness_sha256=digest(raw),provenance_sha256=digest(prov),
                seconds=perf_counter()-start,
                scope='Raw intermediate body joins only; no global novelty or Lean claim.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def audit(region,folder,banks,out):
    roots,keys,hashes=load_bank(region,folder,banks)
    report=json.loads((out/'report.json').read_text())
    require(report['bank_sha256']==hashes and report['source_sha256']==
            digest(gzip.decompress((folder/'witnesses.tsv.gz').read_bytes())), 'source digest')
    raw=gzip.decompress((out/'witnesses.tsv.gz').read_bytes())
    prov=gzip.decompress((out/'provenance.tsv.gz').read_bytes())
    require(digest(raw)==report['witness_sha256'] and digest(prov)==report['provenance_sha256'],
            'output digest')
    rows=read_solutions(raw.decode());seen=set()
    for line in prov.decode().splitlines():
        key,pk,n,u,sk,i=line.split('\t');n=int(n);i=int(i)
        require(key in rows and key not in seen and pk in roots and sk in keys,'source key')
        _,_,goal,pf=roots[pk];_,_,_,sf=roots[sk]
        bridge=tuple(int(c,16) for c in u)
        require(0<=n<=len(pf) and 0<=i<=len(sf) and len(bridge)<=report['depth'],'cut')
        f=pf[:n]+bridge+sf[i:]
        s,w=rows[key]
        require(len(f)<=23 and play(goal,f)==s and tuple(undo(f))==w and
                region.locate(s)[0]==6576,'bridge provenance')
        seen.add(key)
    require(seen==set(rows) and len(seen)==report['new_targets'],'missing rows')
    return dict(verified=len(seen),unknown_body=report['unknown_body'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('source',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--bank',type=Path,action='append',default=[])
    p.add_argument('--depth',type=int,default=2);p.add_argument('--audit',action='store_true')
    a=p.parse_args();r=Region(a.region)
    print(json.dumps(audit(r,a.source,a.bank,a.output) if a.audit else
                     expand(r,a.source,a.bank,a.output,a.depth),indent=2))


if __name__=='__main__':main()
