"""Propagate frozen short witnesses through owned-region body transitions."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from extend23 import check, rename
from global_checker_body_slack import transitions
from global_checker_region_ingest import Region
from global_checker_target_ownership import Canonical
from model import play, require, undo


def digest(data):
    return sha256(data).hexdigest()


def seeds(region, folder):
    meta=json.loads((folder/'verification.json').read_text())
    data=gzip.decompress((folder/'witnesses.tsv.gz').read_bytes())
    require(digest(data)==meta['witness_sha256'], 'seed digest')
    out={}
    for line in data.decode().splitlines():
        key,raw,word=line.split('\t');s=bytes.fromhex(raw)
        require(digest(s)==key and key not in out and s[24:]==region.bodies[meta['body']],
                'seed identity')
        region.locate(s)
        w=tuple(int(c,16) for c in word)
        check(s,w)
        out[key]=(s,w)
    require(len(out)==meta['verified'], 'seed count')
    return meta,out


def expand(region,folder,out,depth):
    require(not out.exists() and 0<=depth<=5, 'fresh output and bounded depth')
    start=perf_counter()
    meta,roots=seeds(region,folder)
    can=Canonical()
    paths,counts=transitions(can,region,region.bodies[meta['body']],depth)
    best={};candidates=0
    for path,g,b in paths:
        d=len(path);p=can.group[g][0]
        for key,(s,w) in roots.items():
            if d+len(w)>23:continue
            candidates+=1
            target=can.apply(play(s,path),g)
            bi,ci=region.locate(target)
            require(bi==b, 'body action depends on corners')
            word=tuple(rename(p,tuple(undo(path))+w))
            candidate=(len(word),word,key,path,g)
            if target not in best or candidate<best[target]:best[target]=candidate
    out.mkdir(parents=True)
    data=[];prov=[]
    for s,(n,w,key,path,g) in sorted(best.items()):
        check(s,w)
        k=digest(s)
        data.append('\t'.join((k,s.hex(),''.join(format(x,'x') for x in w)))+'\n')
        prov.append('\t'.join((k,key,''.join(format(x,'x') for x in path),str(g)))+'\n')
    data=''.join(data).encode();prov=''.join(prov).encode()
    (out/'witnesses.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
    (out/'provenance.tsv.gz').write_bytes(gzip.compress(prov,mtime=0))
    root_states={s for s,_ in roots.values()}
    bodies=Counter(region.locate(s)[0] for s in best)
    report=dict(source_witness_sha256=meta['witness_sha256'],depth=depth,
                paths_by_depth=dict(counts),owned_transitions=len(paths),
                candidates=candidates,unique=len(best),seed_overlap=len(set(best)&root_states),
                new_vs_seed=len(set(best)-root_states),
                complete_bodies=sum(n==11520 for n in bodies.values()),
                bodies=dict(sorted(bodies.items())),witness_sha256=digest(data),
                provenance_sha256=digest(prov),seconds=perf_counter()-start,
                scope='Positive witnesses in frozen region only; other historical overlap unknown.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def audit(region,folder,out):
    meta,roots=seeds(region,folder)
    report=json.loads((out/'report.json').read_text())
    require(report['source_witness_sha256']==meta['witness_sha256'],'source identity')
    raw=gzip.decompress((out/'witnesses.tsv.gz').read_bytes())
    prov=gzip.decompress((out/'provenance.tsv.gz').read_bytes())
    require(digest(raw)==report['witness_sha256'] and digest(prov)==report['provenance_sha256'],
            'output digest')
    words={}
    for line in raw.decode().splitlines():
        key,s,w=line.split('\t');s=bytes.fromhex(s)
        require(digest(s)==key and key not in words, 'target key')
        region.locate(s);word=tuple(int(c,16) for c in w)
        check(s,word);words[key]=(s,word)
    can=Canonical();seen=set()
    for line in prov.decode().splitlines():
        key,root,path,g=line.split('\t');g=int(g)
        require(key in words and key not in seen and root in roots and
                0<=g<576 and len(path)<=report['depth'],'provenance index')
        seen.add(key)
        s,w=roots[root];u=tuple(int(c,16) for c in path)
        t=can.apply(play(s,u),g)
        v=tuple(rename(can.group[g][0],tuple(undo(u))+w))
        require((t,v)==words[key], 'provenance replay')
    require(seen==set(words) and len(seen)==report['unique'], 'missing provenance')
    return dict(verified=len(seen),new_vs_seed=len({s for s,_ in words.values()}-
                                                 {s for s,_ in roots.values()}))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('snapshot',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--depth',type=int,default=5)
    p.add_argument('--audit',action='store_true')
    a=p.parse_args();r=Region(a.region)
    print(json.dumps(audit(r,a.snapshot,a.output) if a.audit else
                     expand(r,a.snapshot,a.output,a.depth),indent=2))


if __name__=='__main__':main()
