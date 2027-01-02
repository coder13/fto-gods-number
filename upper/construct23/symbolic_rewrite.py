"""Target-owned ordered products based at previously certified bodies.

A source state with a recorded ≤23-turn solution can be followed by ≤5
ordinary moves, with exact commuting and same-face reductions at the boundary. The source is selected by a body-projection meet, and every
positive is reconstructed and independently replayed. No new direct solves.
"""
import argparse
from collections import defaultdict, Counter
import gzip, hashlib, json, sys, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE/'body_pilot'),str(HERE),str(ROOT/'lower/h200')]
from model import solved,identity,moves,step,play,undo,allow,corner_tree,frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from wave_neighbor_cover import bundles
from universal_corners import word,fmt,simplify
from short_rewrites import reducer,parse

def sha(b): return hashlib.sha256(b).hexdigest()
def bs(b,m): return bytes(b[j-24] for j in m[24:])

def main():
    p=argparse.ArgumentParser()
    p.add_argument('targets',type=Path)
    p.add_argument('--stage',type=int,default=282)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--rules',type=Path,default=HERE/'short-rewrites/rules.tsv')
    p.add_argument('--long-rules',type=Path)
    p.add_argument('--near',action='store_true',help='Retain two shortest distinct 24–25 turn candidates per target')
    a=p.parse_args(); t0=time.monotonic()
    rules={parse(u):parse(v) for u,v in (l.split('\t') for l in a.rules.read_text().splitlines())}
    long_rules={}
    if a.long_rules:
        long_rules={parse(u):parse(v) for u,v in (l.split('\t') for l in a.long_rules.read_text().splitlines())}
    shorten=reducer(rules,long_rules)
    raw=a.targets.read_bytes()
    targets={k:bytes.fromhex(s) for k,s in (l.split() for l in raw.decode().splitlines())}
    corners=sorted(corner_tree()); ci={c:i for i,c in enumerate(corners)}
    sources={}; hashes={}; hist=Counter()
    for folder in bundles(a.stage):
        for row,rec in json.loads((folder/'manifest.json').read_text()).items():
            data=gzip.decompress((folder/f'{row}.txt.gz').read_bytes())
            assert sha(data)==rec['ledger_sha256'] and row not in hashes
            hashes[row]=sha(data)
            lines=data.decode().splitlines()
            body=bytes.fromhex(rec['body'])
            assert lines[0]=='FTO1 '+body.hex() and len(lines)==11521
            words=lines[1:]
            for w in words:
                hist[0 if w=='-' else len(w)]+=1
            sources[row]=(body,words)
    assert len(hashes)==a.stage
    t1=time.monotonic()
    # Every normalized prefix through three turns. Commuting normalization
    # preserves the full action, including corners.
    paths=[]
    def walk(s,w):
        paths.append((w,s))
        if len(w)<3:
            for m in range(16):
                if not w or allow[16*w[-1]+m]:
                    walk(bs(s,moves[m]),w+(m,))
    walk(identity[24:],())
    left=defaultdict(list)
    for row,(body,_) in sources.items():
        for w,pbody in paths:
            left[bytes(body[j-24] for j in pbody)].append((row,w))
    t2=time.monotonic()
    reverse=[()]+[(m,) for m in range(16)]+[(m,n) for m in range(16) for n in range(16)]
    bybody=defaultdict(list)
    for k,s in targets.items(): bybody[s[24:]].append(k)
    renames=[]
    for p,c in ACTIONS:
        inv=bytes(p.index(i) for i in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        assert all(step(moves[m],p)==step(p,moves[rename[m]]) for m in range(16))
        assert {transform(f,p,c) for f in frames}==set(frames)
        renames.append(tuple(rename.index(i) for i in range(16)))
    found={}; near={}; joins=0; probes=0; charged=0; reduced_hits=0
    for body,keys in bybody.items():
        for g,(p,c) in enumerate(ACTIONS):
            b=bytes(c[body[j-24]] for j in p[24:])
            for q in reverse:
                z=b
                for m in q: z=bs(z,moves[m])
                probes+=1
                matches=left.get(z,())
                for row,u in matches:
                    joins+=1
                    src,short=sources[row]
                    route=u+tuple(undo(q))
                    for key in keys:
                        target=transform(targets[key],p,c)
                        prior=play(target,undo(route))
                        assert prior[24:]==src
                        idx=ci.get(prior[:24])
                        assert idx is not None
                        rawword=short[idx]
                        w=word(rawword) if rawword!='-' else ()
                        rawsolution=tuple(undo(route))+w
                        if len(rawsolution)<=23: charged+=1
                        candidate0=shorten(rawsolution)
                        if len(candidate0)>25: continue
                        if len(candidate0)>23:
                            if a.near:
                                v=tuple(renames[g][m] for m in candidate0)
                                opts=near.setdefault(key,set())
                                opts.add(v)
                                if len(opts)>2:
                                    opts.remove(max(opts,key=lambda x:(len(x),x)))
                            continue
                        if len(rawsolution)>23: reduced_hits+=1
                        candidate=tuple(renames[g][m] for m in candidate0)
                        assert len(candidate)<=23 and play(targets[key],candidate) in frames
                        old=found.get(key)
                        record=(candidate,row,idx,route,g,w)
                        if old is None or (len(candidate),candidate)<(len(old[0]),old[0]):
                            found[key]=record
    t3=time.monotonic()
    for key,(w,*_) in found.items(): check(targets[key],w)
    t4=time.monotonic()
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'sources.json').write_text(json.dumps(hashes,indent=2,sort_keys=True)+'\n')
    (a.output/'solutions.tsv').write_text(''.join(
        f'{k}\t{fmt(w)}\t{row}\t{i}\t{fmt(route)}\t{g}\t{fmt(sw)}\n'
        for k,(w,row,i,route,g,sw) in sorted(found.items())))
    (a.output/'residual.tsv').write_text(''.join(f'{k}\t{s.hex()}\n' for k,s in sorted(targets.items()) if k not in found))
    if a.near:
        (a.output/'near.tsv').write_text(''.join(
            f'{k}\t{fmt(w)}\n' for k,ws in sorted(near.items()) if k not in found
            for w in sorted(ws,key=lambda x:(len(x),x))))
    report=dict(target_sha256=sha(raw),stage=a.stage,source_bodies=len(hashes),
        short_source_bodies=sum(any(w=="-" or len(w)<=18 for w in words) for _,words in sources.values()),short_source_words=sum(v for k,v in hist.items() if k<=18),
        targets=len(targets),target_bodies=len(bybody),prefixes=len(paths),body_index_entries=sum(map(len,left.values())),
        reverse_probes=probes,body_joins=joins,charged_hits=charged,reduced_boundary_hits=reduced_hits,rule_count=len(rules),long_rule_count=len(long_rules),solved=len(found),residual=len(targets)-len(found),
        seconds=dict(source_prefill=round(t1-t0,3),index=round(t2-t1,3),
                     join=round(t3-t2,3),dual_replay=round(t4-t3,3)),
        scope='Frozen target panel, recorded source ledgers at stage 282, ≤23 recorded source + ≤5 entrance, using 6-to-5 labelled-site rewrites and commuting reductions. Full-state positives dual-replayed; no global novelty claim.')
    (a.output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
if __name__=='__main__': main()
