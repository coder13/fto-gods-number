"""Join verified scrambles at equal intermediate bodies, preserving turn budgets."""
import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from extend23 import check
from global_checker_region_ingest import Region
from global_checker_region_neighbors_audit import read_solutions
from model import play, require, undo


def digest(x):return sha256(x).hexdigest()


def load(region,folder):
    data=gzip.decompress((folder/'witnesses.tsv.gz').read_bytes())
    meta=json.loads((folder/'report.json').read_text())
    require(digest(data)==meta['union_sha256'],'source digest')
    rows=read_solutions(data.decode())
    require(len(rows)==meta['union'],'source count')
    out={}
    for k,(s,w) in rows.items():
        b,_=region.locate(s)
        require(b==6576,'source body')
        goal=check(s,w)
        f=tuple(undo(w))
        require(play(goal,f)==s,'source forward')
        out[k]=(s,w,goal,f)
    return out


def index(roots):
    # One shortest prefix for each intermediate full coloured state.
    prefixes={}
    cuts=[]
    for k,(_,_,goal,f) in roots.items():
        x=goal
        for i in range(len(f)+1):
            candidate=(i,k)
            if x not in prefixes or candidate<prefixes[x]:prefixes[x]=candidate
            cuts.append((k,i,x,f[i:]))
            if i<len(f):x=play(x,(f[i],))
    bodies=defaultdict(list)
    for x,(n,k) in prefixes.items():bodies[x[24:]].append((n,k,x))
    return bodies,cuts


def pilot(region,folder,out,limit):
    require(not out.exists(),'fresh output')
    start=perf_counter()
    roots=load(region,folder)
    bodies,cuts=index(roots)
    known={s for s,_,_,_ in roots.values()}
    best={};pairs=0
    for sk,i,x,suffix in cuts:
        for n,pk,y in bodies[x[24:]]:
            if n+len(suffix)>23:continue
            pairs+=1
            z=play(y,suffix)
            require(z[24:]==roots[sk][0][24:],'body transfer')
            if z in known:continue
            b,_=region.locate(z);require(b==6576,'target body')
            f=roots[pk][3][:n]+suffix
            w=tuple(undo(f))
            candidate=(len(w),w,pk,n,sk,i)
            if z not in best or candidate<best[z]:best[z]=candidate
        require(len(best)<=limit,'candidate limit exceeded')
    out.mkdir(parents=True)
    rows=[];provenance=[]
    for s,(n,w,pk,cut,sk,i) in sorted(best.items()):
        check(s,w);key=digest(s)
        rows.append('\t'.join((key,s.hex(),''.join(format(m,'x') for m in w)))+'\n')
        provenance.append(f'{key}\t{pk}\t{cut}\t{sk}\t{i}\n')
    raw=''.join(rows).encode();prov=''.join(provenance).encode()
    (out/'witnesses.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    (out/'provenance.tsv.gz').write_bytes(gzip.compress(prov,mtime=0))
    report=dict(source_count=len(roots),prefix_states=sum(map(len,bodies.values())),
                prefix_bodies=len(bodies),cuts=len(cuts),affordable_pairs=pairs,
                new_targets=len(best),unknown_body=11520-len(roots)-len(best),
                witness_sha256=digest(raw),provenance_sha256=digest(prov),
                source_sha256=digest(gzip.decompress((folder/'witnesses.tsv.gz').read_bytes())),
                seconds=perf_counter()-start,
                scope='Positive recombination within body 6576 only. No global novelty or Lean claim.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def audit(region,folder,out):
    roots=load(region,folder)
    report=json.loads((out/'report.json').read_text())
    require(report['source_sha256']==digest(gzip.decompress((folder/'witnesses.tsv.gz').read_bytes())),
            'source identity')
    raw=gzip.decompress((out/'witnesses.tsv.gz').read_bytes())
    prov=gzip.decompress((out/'provenance.tsv.gz').read_bytes())
    require(digest(raw)==report['witness_sha256'] and digest(prov)==report['provenance_sha256'],
            'output identity')
    rows=read_solutions(raw.decode());known={s for s,_,_,_ in roots.values()}
    seen=set()
    for line in prov.decode().splitlines():
        k,pk,n,sk,i=line.split('\t');n=int(n);i=int(i)
        require(k in rows and k not in seen and pk in roots and sk in roots,'provenance key')
        s,w=rows[k];require(s not in known and region.locate(s)[0]==6576,'new target')
        _,_,pg,pf=roots[pk];_,_,sg,sf=roots[sk]
        require(0<=n<=len(pf) and 0<=i<=len(sf),'cut range')
        a=play(pg,pf[:n]);b=play(sg,sf[:i])
        require(a[24:]==b[24:],'unequal intermediate body')
        forward=pf[:n]+sf[i:]
        require(len(forward)<=23 and play(pg,forward)==s and tuple(undo(forward))==w,
                'recombined replay')
        seen.add(k)
    require(seen==set(rows) and len(seen)==report['new_targets'],'provenance completeness')
    return dict(verified=len(seen),unknown_body=report['unknown_body'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('source',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--audit',action='store_true')
    p.add_argument('--limit',type=int,default=11520)
    a=p.parse_args();r=Region(a.region)
    print(json.dumps(audit(r,a.source,a.output) if a.audit else
                     pilot(r,a.source,a.output,a.limit),indent=2))


if __name__=='__main__':main()
