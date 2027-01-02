"""Target-owned 32-edge x 256-centre-pair preflight with sparse corner masks.

The input is an ownership.tsv.gz from global_checker_target_ownership.py.
The independent stratum samples uniform free edge orbits and uniform balanced
centre pairs. The producer stratum deliberately conditions on occupied edges.
Only the supplied producer ledger is credited. No full-puzzle credit follows.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from math import factorial
from pathlib import Path
from random import Random
from time import perf_counter

from family_wave_mixed_incidence_verify import AS, BS
from family_wave_mixed_kernel import chain
from global_checker_target_ownership import Canonical, shard
from extend23 import check
from model import play, frames
from model import corner_tree, moves, parity, require, solved

N=369600
NC=11520


def unrank(n):
    """Lexicographic unranking of 12 entries with four colours repeated 3x."""
    require(0<=n<N,'centre rank')
    counts=[3]*4;out=[]
    for remaining in range(12,0,-1):
        for c in range(4):
            if not counts[c]:continue
            counts[c]-=1
            size=factorial(remaining-1)
            for k in counts:size//=factorial(k)
            if n<size:
                out.append(c);break
            n-=size;counts[c]+=1
        else:raise ValueError('centre unranking')
    require(n==0 and not any(counts),'centre remainder')
    return out


def group_check():
    tables,strong,levels,_=chain(moves)
    sizes=[len(t) for t in tables]
    require(__import__('math').prod(sizes[:24])==NC and
            __import__('math').prod(sizes[24:36])==factorial(12)//2,
            'independent corner and edge projection')
    require(__import__('math').prod(sizes[:36])==NC*factorial(12)//2,
            'corner/edge direct product size')
    require(__import__('math').prod(sizes[36:])==(factorial(12)//2)**2,
            'centre kernel size')
    for g,level in zip(strong,levels):
        if level>=36:
            require(g[:36]==bytes(range(36)) and all(
                {g[i] for i in sites}==set(sites) and
                parity([sites.index(g[i]) for i in sites])==0 for sites in (AS,BS)),
                'centre kernel parity')
    require(all({m[i] for i in sites}==set(sites) for m in moves for sites in (AS,BS)),
            'centre orbit')
    require(all(parity([m[i]-24 for i in range(24,36)])==0 for m in moves),
            'edge parity')
    return sizes


def read_producer(path,corners,can):
    rows={};by_body=defaultdict(dict);by_edge=defaultdict(set)
    with gzip.open(path,'rt') as f:
        for line in f:
            h,raw,c,owner,status,source,word=line.rstrip('\n').split('\t')
            body=bytes.fromhex(raw);c=int(c)
            require(len(body)==36 and int(h)==shard(body) and 0<=c<NC,'target key')
            require(status in ('proven','unknown') and (status=='proven')==(word!='-'),
                    'target status')
            key=(body,c);require(key not in rows,'duplicate producer key')
            # Each stored key must already be canonical under the full group.
            require(can.key(corners[c]+body)[0]==corners[c]+body,'producer canonicality')
            rows[key]=status;by_body[body][c]=status;by_edge[body[:12]].add(body)
    return rows,by_body,by_edge


def edge_min(can,state):
    vals=[bytes(get(state)).translate(c) for get,c in can.edge]
    best=min(vals)
    return best,tuple(i for i,v in enumerate(vals) if v==best)


def body_at(edge,pair):
    a,b=divmod(pair,N)
    out=bytearray(solved);out[24:36]=edge
    for sites,rank in ((AS,a),(BS,b)):
        colours=sorted({solved[i] for i in sites})
        require(len(colours)==4,'palette')
        for i,c in zip(sites,unrank(rank)):
            out[i]=colours[c]
    return bytes(out[24:])


def independent_edges(can,rng):
    out=[];seen=set()
    while len(out)<32:
        edge=list(range(24,36));rng.shuffle(edge)
        if parity(edge):continue
        s=solved[:24]+bytes(edge)+solved[36:]
        e,gs=edge_min(can,s)
        if len(gs)!=1 or e in seen:continue
        seen.add(e);out.append(e)
    return out


def run_panel(edges,by_body,can,rng,label,out):
    masks=bytearray();proof_masks=bytearray();manifest=[]
    touched=proven=0;occupied_edges=0;body_hits=0
    for ei,edge in enumerate(edges):
        _,gs=edge_min(can,solved[:24]+edge+solved[36:])
        require(len(gs)==1 and _==edge,'canonical free edge')
        occupied_edges+=any(b[:12]==edge for b in by_body)
        for pair in sorted(rng.sample(range(N*N),256)):
            body=body_at(edge,pair)
            # A free edge has a unique frame, so no further centre or corner
            # canonicalization is necessary. The same holds for all corners.
            require(gs[0]==0 and can.apply(solved[:24]+body,0)[24:]==body,
                    'free frame identity control')
            manifest.append(f'{ei}\t{pair}\t{body.hex()}\n')
            mask=bytearray(NC//8);proof=bytearray(NC//8)
            entries=by_body.get(body,{})
            body_hits+=bool(entries)
            for corner,status in entries.items():
                mask[corner//8] |= 1 << (corner%8)
                touched+=1
                if status=='proven':
                    proof[corner//8] |= 1 << (corner%8);proven+=1
            masks.extend(mask);proof_masks.extend(proof)
    text=''.join(manifest).encode()
    (out/f'{label}-bodies.tsv.gz').write_bytes(gzip.compress(text,mtime=0))
    (out/f'{label}-seen.bin.gz').write_bytes(gzip.compress(masks,mtime=0))
    (out/f'{label}-proven.bin.gz').write_bytes(gzip.compress(proof_masks,mtime=0))
    require(len(masks)==len(edges)*256*1440,'mask size')
    return dict(edges=len(edges),body_pairs=len(manifest),corner_capacity=len(manifest)*NC,
                occupied_edges=occupied_edges,occupied_bodies=body_hits,
                seen=touched,proven=proven,unknown=len(manifest)*NC-proven,
                mask_bytes_each=len(masks),manifest_sha256=sha256(text).hexdigest(),
                seen_sha256=sha256(masks).hexdigest(),proven_sha256=sha256(proof_masks).hexdigest())


def audit_lists(path,rows,corners,panels,can):
    """Replay source evidence, then compare exact union under multiple merge orders."""
    lists=defaultdict(list)
    with gzip.open(path,'rt') as f:
        for line in f:
            bid,raw,c,word=line.rstrip('\n').split('\t')
            body=bytes.fromhex(raw);c=int(c);key=(body,c)
            require(key in rows and 0<=c<NC,'source key')
            if word!='-':
                w=tuple(int(x,16) for x in word)
                require(len(w)<=23,'source budget')
                check(corners[c]+body,w)
            lists[bid].append((body,c,word!='-'))
    require(lists,'empty source lists')
    reports={}
    for label,bodies in panels.items():
        domain=set(bodies)
        def merge(order):
            seen={};proven={};events=[]
            for bid in order:
                ns=np=0
                for body,c,ok in lists[bid]:
                    if body not in domain:continue
                    bit=1<<c
                    before=seen.get(body,0);seen[body]=before|bit
                    ns+=not bool(before&bit)
                    if ok:
                        before=proven.get(body,0);proven[body]=before|bit
                        np+=not bool(before&bit)
                events.append(dict(source=bid,new_seen=ns,new_proven=np))
            return seen,proven,events
        order=sorted(lists)
        seen,proven,events=merge(order)
        rs,rp,_=merge(reversed(order))
        ds,dp,again=merge(order+order)
        require((seen,proven)==(rs,rp)==(ds,dp),'order-independent union')
        require(all(e['new_seen']==e['new_proven']==0 for e in again[len(order):]),
                'repeated source adds no credit')
        expected={(b,c):status for (b,c),status in rows.items() if b in domain}
        actual={(b,c):'proven' if proven.get(b,0)&(1<<c) else 'unknown'
                for b,mask in seen.items() for c in range(NC) if mask&(1<<c)}
        require(actual==expected,'aggregate ledger agreement')
        reports[label]=dict(bodies=len(domain),seen=sum(m.bit_count() for m in seen.values()),
                            proven=sum(m.bit_count() for m in proven.values()),
                            repeated_list_new=0,reverse_equal=True,events=events)
    return reports


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ownership',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--lists',type=Path,help='source-lists.tsv.gz for independent replay and incremental audit')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    start=perf_counter();rng=Random(3225611520);can=Canonical()
    corners=sorted(corner_tree());require(len(corners)==NC,'corner count')
    group_check();rows,by_body,by_edge=read_producer(a.ownership,corners,can)
    prepared=perf_counter()
    independent=independent_edges(can,rng)
    available=[]
    for edge in sorted(by_edge):
        e,gs=edge_min(can,solved[:24]+edge+solved[36:])
        if e==edge and len(gs)==1:available.append(edge)
    require(len(available)>=32,'producer edge supply')
    selected=rng.sample(available,32)
    aresult=run_panel(independent,by_body,can,rng,'independent',a.output)
    bresult=run_panel(selected,by_body,can,rng,'producer',a.output)
    # One separately reported positive stratum chooses a known occupied body
    # and corner per selected edge, so a zero uniform draw cannot mask a bug.
    controls=[]
    for e in selected:
        body=min(by_edge[e]);corner=min(by_body[body])
        require(can.key(corners[corner]+body)[0]==corners[corner]+body,'positive control')
        controls.append([body.hex(),corner,by_body[body][corner]])
    # A nonfree edge uses its stabilizer to canonicalize bodies and corners.
    e,gs=edge_min(can,solved)
    require(len(gs)>1,'nonfree edge control')
    k,g=can.key(solved)
    for i in gs:
        require(can.key(can.apply(solved,i))[0]==k,'nonfree symmetry control')
    union_audit=None
    if a.lists:
        def read_bodies(label):
            with gzip.open(a.output/f'{label}-bodies.tsv.gz','rt') as f:
                return [bytes.fromhex(line.rstrip('\n').split('\t')[2]) for line in f]
        panels={label:read_bodies(label) for label in ('independent','producer')}
        panels['known_touched_controls']=[bytes.fromhex(x[0]) for x in controls]
        union_audit=audit_lists(a.lists,rows,corners,panels,can)
    report=dict(union_audit=union_audit,seed=3225611520,input_sha256=sha256(a.ownership.read_bytes()).hexdigest(),
                producer_keys=len(rows),independent=aresult,producer_selected=bresult,
                occupied_controls=controls,nonfree_control_edge_stabilizer=len(gs),
                preparation_seconds=prepared-start,total_seconds=perf_counter()-start,
                scope='Only supplied producer receipts. Uniform conditional free-edge orbits and centre pairs; no global coverage claim.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='occupied_controls'},indent=2))


if __name__=='__main__':
    main()
