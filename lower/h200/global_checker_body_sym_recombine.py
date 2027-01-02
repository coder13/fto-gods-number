"""Join prefixes and suffixes after transporting equal intermediate bodies."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import json
import gzip
from pathlib import Path
from time import perf_counter

from extend23 import inverse, check, rename
from global_checker_body_recombine import load, digest
from global_checker_region_ingest import Region
from global_checker_region_neighbors_audit import read_solutions
from global_checker_target_ownership import Canonical
from model import frames, identity, play, require, solved, undo


def load_bank(region,folder,banks):
    roots=load(region,folder)
    suffix_keys=set(roots)
    hashes=[]
    for path in banks:
        raw=gzip.decompress(path.read_bytes())
        hashes.append(digest(raw))
        for k,(s,w) in read_solutions(raw.decode()).items():
            if k in roots:continue
            goal=check(s,w)
            f=tuple(undo(w))
            require(play(goal,f)==s,'bank forward')
            roots[k]=(s,w,goal,f)
    return roots,suffix_keys,hashes


def index(can,roots,suffix_keys):
    @lru_cache(maxsize=None)
    def normalize(body):
        probe=solved[:24]+body
        edges=[bytes(get(probe)).translate(c) for get,c in can.edge]
        edge=min(edges)
        images=[(can.apply(probe,i)[24:],i) for i,e in enumerate(edges) if e==edge]
        canonical=min(b for b,_ in images)
        return canonical,tuple(i for b,i in images if b==canonical)

    prefixes={}
    cuts=[]
    for k,(_,_,goal,f) in roots.items():
        x=goal
        for i in range(len(f)+1):
            body,gs=normalize(x[24:])
            for g in gs:
                y=can.apply(x,g)
                require(y[24:]==body,'body normalization')
                candidate=(i,k,g)
                if y not in prefixes or candidate<prefixes[y]:prefixes[y]=candidate
            if k in suffix_keys:cuts.append((k,i,gs[0],body,len(f)-i))
            if i<len(f):
                from model import play
                x=play(x,(f[i],))
    by_body=defaultdict(list)
    for state,(n,k,g) in prefixes.items():by_body[state[24:]].append((n,k,g,state))
    return by_body,cuts,normalize.cache_info().currsize


def count(region,folder,banks=()):
    start=perf_counter();roots,keys,hashes=load_bank(region,folder,banks);can=Canonical()
    bodies,cuts,raw_bodies=index(can,roots,keys)
    hist=Counter();pairs=0;max_bucket=0
    for rows in bodies.values():max_bucket=max(max_bucket,len(rows))
    for _,_,_,body,remaining in cuts:
        n=sum(cost+remaining<=23 for cost,_,_,_ in bodies[body])
        pairs+=n
        hist[n]+=1
    return dict(sources=len(roots),suffix_sources=len(keys),bank_sha256=hashes,cuts=len(cuts),raw_mid_bodies=raw_bodies,
                canonical_mid_bodies=len(bodies),prefix_states=sum(map(len,bodies.values())),
                largest_bucket=max_bucket,affordable_pairs=pairs,
                seconds=perf_counter()-start,
                scope='Preflight only. Pair count is not distinct new targets.')


def transform_back(can,g,s):
    p,c=can.group[g]
    return play(s,()) if g==0 else bytes(s[inverse(p)[i]] for i in identity).translate(inverse(c)+bytes(196))


def forward_proof(can,roots,pk,n,g,sk,i,h):
    _,_,pg,pf=roots[pk]
    _,_,_,sf=roots[sk]
    prefix=tuple(rename(inverse(can.group[h][0]),rename(can.group[g][0],pf[:n])))
    goal=transform_back(can,h,can.apply(pg,g))
    require(goal in frames, 'transported goal')
    forward=prefix+sf[i:]
    return goal,forward


def expand(region,folder,out,banks=()):
    require(not out.exists(),'fresh output')
    start=perf_counter()
    roots,keys,hashes=load_bank(region,folder,banks);can=Canonical()
    bodies,cuts,raw_bodies=index(can,roots,keys)
    known={s for s,_,_,_ in roots.values()}
    best={};pairs=0
    @lru_cache(maxsize=None)
    def corner_map(h,suffix):
        p,c=can.group[h]
        ip,ic=inverse(p),inverse(c)
        q=play(identity,suffix)
        src=bytes(ip[q[j]] for j in range(24))
        require(all(i<24 for i in src),'corner source')
        return src,ic
    for sk,i,h,body,remaining in cuts:
        suffix=roots[sk][3][i:]
        src,ic=corner_map(h,suffix)
        target_body=roots[sk][0][24:]
        for n,pk,g,y in bodies[body]:
            if n+remaining>23:continue
            pairs+=1
            corner=bytes(ic[y[j]] for j in src)
            z=corner+target_body
            if z in known:continue
            candidate=(n+remaining,pk,n,g,sk,i,h)
            if z not in best or candidate<best[z]:best[z]=candidate
    out.mkdir(parents=True)
    rows=[];proof=[]
    for s,(_,pk,n,g,sk,i,h) in sorted(best.items()):
        goal,f=forward_proof(can,roots,pk,n,g,sk,i,h)
        require(len(f)<=23 and play(goal,f)==s and region.locate(s)[0]==6576,
                'recombined target')
        w=tuple(undo(f));check(s,w);k=digest(s)
        rows.append('\t'.join((k,s.hex(),''.join(format(m,'x') for m in w)))+'\n')
        proof.append(f'{k}\t{pk}\t{n}\t{g}\t{sk}\t{i}\t{h}\n')
    raw=''.join(rows).encode();prov=''.join(proof).encode()
    (out/'witnesses.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    (out/'provenance.tsv.gz').write_bytes(gzip.compress(prov,mtime=0))
    report=dict(source_count=len(roots),suffix_sources=len(keys),bank_sha256=hashes,raw_mid_bodies=raw_bodies,
                canonical_mid_bodies=len(bodies),affordable_pairs=pairs,
                new_targets=len(best),unknown_body=11520-len(keys)-len(best),
                witness_sha256=digest(raw),provenance_sha256=digest(prov),
                source_sha256=digest(__import__('gzip').decompress((folder/'witnesses.tsv.gz').read_bytes())),
                seconds=perf_counter()-start,
                scope='Positive recombination using all prefix transporters and one suffix transporter per body.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def audit(region,folder,out,banks=()):
    import gzip
    from global_checker_region_neighbors_audit import read_solutions
    roots,keys,hashes=load_bank(region,folder,banks);can=Canonical()
    report=json.loads((out/'report.json').read_text())
    require(report['bank_sha256']==hashes,'bank identity')
    raw=gzip.decompress((out/'witnesses.tsv.gz').read_bytes())
    prov=gzip.decompress((out/'provenance.tsv.gz').read_bytes())
    require(digest(raw)==report['witness_sha256'] and digest(prov)==report['provenance_sha256']
            and digest(gzip.decompress((folder/'witnesses.tsv.gz').read_bytes()))==report['source_sha256'],
            'digest')
    rows=read_solutions(raw.decode());seen=set()
    for line in prov.decode().splitlines():
        k,pk,n,g,sk,i,h=line.split('\t')
        n,g,i,h=map(int,(n,g,i,h))
        require(k in rows and k not in seen and pk in roots and sk in roots and
                0<=g<576 and 0<=h<576, 'provenance')
        goal,f=forward_proof(can,roots,pk,n,g,sk,i,h)
        s,w=rows[k]
        require(0<=n<=len(roots[pk][3]) and 0<=i<=len(roots[sk][3]) and
                len(f)<=23 and play(goal,f)==s and tuple(undo(f))==w and
                region.locate(s)[0]==6576, 'transport replay')
        seen.add(k)
    require(seen==set(rows) and len(seen)==report['new_targets'], 'row count')
    return dict(verified=len(seen),unknown_body=report['unknown_body'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('source',type=Path)
    p.add_argument('--output',type=Path)
    p.add_argument('--expand',type=Path)
    p.add_argument('--audit',action='store_true')
    p.add_argument('--bank',type=Path,action='append',default=[])
    a=p.parse_args()
    region=Region(a.region)
    if a.audit:
        require(a.expand is not None,'audit output path')
        report=audit(region,a.source,a.expand,a.bank)
    elif a.expand:
        report=expand(region,a.source,a.expand,a.bank)
    else:
        report=count(region,a.source,a.bank)
    out=json.dumps(report,indent=2)+'\n'
    if a.output:a.output.write_text(out)
    print(out,end='')


if __name__=='__main__':main()
