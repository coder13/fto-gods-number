"""Measure positive-only neighbor coverage from verified shortlex rewrites."""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
from itertools import product
import json
from operator import itemgetter
from pathlib import Path
import random
from time import perf_counter

from global_checker_shortlex import rank
from global_checker_target_ownership import Canonical
from model import frames, identity, moves, play, require, solved, undo
from positive import convert, stickers32
from repeated_edge.dual_replay import DualVerifier

HERE=Path(__file__).resolve().parent
RULES=HERE/'results/family-wave/shortlex-rules-depth6.txt.gz'
RULE_SHA='79ed581a69e68abc3595b6cde9502b5affc3dbf7841a4d0723868c2fefbf7899'
HEX='0123456789abcdef'

def decode(s):
    return tuple(int(c,16) for c in s) if s!='-' else ()

def encode(w):
    return ''.join(HEX[m] for m in w) or '-'

def rule_tables():
    raw=gzip.decompress(RULES.read_bytes())
    require(hashlib.sha256(raw).hexdigest()==RULE_SHA,'rule digest')
    geo={convert.move(name):bytes(p) for name,p in stickers32.moves().items()}
    geo_id=bytes(range(72))
    def physical(w):
        p=geo_id
        for m in w:p=bytes(p[i] for i in geo[m])
        return p
    # Pair rules cover all possible adjacent cancellations and commutations.
    best={identity:''}
    for n in (1,2):
        for w in product(range(16),repeat=n):
            text=encode(w);p=play(identity,w)
            if p not in best or rank(text)<rank(best[p]):best[p]=text
    pair={}
    for w in product(range(16),repeat=2):
        a=encode(w);b=best[play(identity,w)]
        if rank(b)<rank(a):
            require(physical(w)==physical(decode(b)),'physical pair identity')
            pair[a]=b
    extra={}
    for line in raw.decode().splitlines():
        a,b=line.split()
        require(rank(b)<rank(a) and play(identity,decode(a))==play(identity,decode(b)),
                'native identity')
        require(physical(decode(a))==physical(decode(b)),'physical identity')
        require(a not in extra,'duplicate rule')
        extra[a]=b
    require(len(extra)==24540,'rule count')
    return pair,extra

def reduce_word(w,pair,extra,budget):
    # Every rewrite strictly decreases shortlex. Bound work and retain only
    # positive witnesses; failure does not imply a distance lower bound.
    s=w;i=0;steps=0
    while len(s)>budget and i<len(s)-1:
        found=False
        for n in (2,5,6):
            if i+n>len(s):continue
            b=(pair if n==2 else extra).get(s[i:i+n])
            if b is None:continue
            s=s[:i]+b+s[i+n:]
            i=max(0,i-5);steps+=1;found=True
            if steps>=200:return None,True
            break
        if not found:i+=1
    return (s if len(s)<=budget else None),False

def run(snapshot,output,sample,seed):
    start=perf_counter()
    raw=gzip.decompress((snapshot/'verified.tsv.gz').read_bytes())
    report=json.loads((snapshot/'report.json').read_text())
    require(hashlib.sha256(raw).hexdigest()==report['verified_sha256'],'snapshot digest')
    sources=[(bytes.fromhex(x),w) for _,x,w in
             (line.split() for line in raw.decode().splitlines())]
    pair,extra=rule_tables()
    can=Canonical()
    @lru_cache(maxsize=16384)
    def edge_frame(edge):
        s=bytes(24)+edge+bytes(24)
        values=[bytes(get(s)).translate(c) for get,c in can.edge]
        low=min(values);ties=[i for i,v in enumerate(values) if v==low]
        return ties[0] if len(ties)==1 else None
    def key(s):
        g=edge_frame(s[24:36])
        return can.apply(s,g) if g is not None else can.key(s)[0]
    originals={key(x) for x,w in sources}
    # Depth two uses a fixed seeded subset, independent of success.
    pool=[i for i,(_,w) in enumerate(sources) if len(decode(w))>=22]
    chosen=set(random.Random(seed).sample(pool,min(sample,len(pool))))
    seen_base=set(originals);seen_all=set(originals)
    accepted={};stats={}
    with DualVerifier(3) as verifier:
        for x,w in sources:verifier.add(x,decode(w))
        require(verifier.verify()==len(sources),'source replay')
        verifier.reset()
        for depth in (1,2):
            t=perf_counter()
            base=set();advanced={};counts=Counter()
            for i,(x,w) in enumerate(sources):
                if depth==2 and i not in chosen:continue
                for ext in product(range(16),repeat=depth):
                    # Reduce redundant two-turn extensions to distinct normal paths.
                    if depth==2 and ext[0]%8==ext[1]%8:continue
                    counts['attempted']+=1
                    candidate=encode(undo(ext))+w if w!='-' else encode(undo(ext))
                    simple,_=reduce_word(candidate,pair,{},23)
                    improved,capped=reduce_word(candidate,pair,extra,23)
                    counts['capped']+=capped
                    if simple is None and improved is None:continue
                    y=play(x,ext);k=key(y)
                    if simple is not None:
                        counts['simple_routes']+=1;base.add(k)
                    if improved is not None:
                        counts['advanced_routes']+=1
                        if k not in advanced:advanced[k]=(y,decode(improved),i,ext)
            # Both sets use the same input and the union from previous depths.
            new=set(advanced)-seen_all-base
            for k in sorted(new):
                y,w,i,ext=advanced[k]
                require(play(y,w) in frames and len(w)<=23,'rewrite replay')
                verifier.add(y,w)
                accepted[k]=(y,w,i,ext)
            stats[str(depth)]=dict(**counts,simple_unique=len(base-seen_base),
                advanced_unique=len(set(advanced)-seen_all),
                additional_vs_simple=len(new),seconds=perf_counter()-t)
            seen_base.update(base)
            seen_all.update(base);seen_all.update(advanced)
        require(verifier.verify()==len(accepted),'new witness dual replay')
    # A depth-one addition can also occur in the depth-two simple union.
    # Compare against the entire baseline before publishing marginal credit.
    accepted={k:v for k,v in accepted.items() if k not in seen_base}
    indexed_raw=gzip.decompress((snapshot/'local-indexed.tsv.gz').read_bytes())
    indexed={bytes.fromhex(l) for l in indexed_raw.decode().splitlines()}
    manifest=(snapshot/'local-bundle-manifest.json').read_bytes()
    require(hashlib.sha256(manifest).hexdigest()==
            json.loads((snapshot/'local-snapshot.json').read_text())['bundle_sha256'],
            'bundle digest')
    bodies={key(solved[:24]+bytes.fromhex(v['body']))[24:]
            for v in json.loads(manifest).values()}
    universe=set(json.loads(gzip.decompress((snapshot/'global-universe.json.gz').read_bytes()))['universe'])
    overlap=Counter()
    for k in accepted:
        overlap['indexed']+=k in indexed
        overlap['complete_body']+=k[24:] in bodies
        full_min=min(can.apply(k,g) for g in range(576))
        overlap['global_universe']+=hashlib.sha256(full_min).hexdigest() in universe
    output.mkdir(parents=True,exist_ok=False)
    lines=[]
    for k,(y,w,i,ext) in sorted(accepted.items()):
        lines.append('\t'.join((k.hex(),y.hex(),encode(w),str(i),encode(ext))))
    data=('\n'.join(lines)+'\n').encode() if lines else b''
    (output/'witnesses.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
    result=dict(source_sha256=hashlib.sha256(raw).hexdigest(),rule_sha256=RULE_SHA,
        sources=len(sources),depth2_sample=len(chosen),seed=seed,depths=stats,
        simple_union=len(seen_base),combined_union=len(seen_all),
        additional_dual_replayed=len(accepted),frozen_overlap=dict(overlap),
        additional_bodies=len({k[24:] for k in accepted}),
        witness_sha256=hashlib.sha256(data).hexdigest(),
        seconds=perf_counter()-start,
        scope='Positive-only union vs adjacent reductions on the same source extensions. '
              'No historical global deduplication or complete-family credit.')
    (output/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--sample',type=int,default=128);p.add_argument('--seed',type=int,default=230032)
    a=p.parse_args();require(a.sample>0,'sample')
    print(json.dumps(run(a.snapshot,a.output,a.sample,a.seed),indent=2))
