"""Exact ownership of a finite union of overlapping checkerboard target blocks.

Keys are full coloured states modulo the 576 paired move symmetries. A block
is an explicit subset of a checkerboard orbit. No absence is an exclusion.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from operator import itemgetter
from pathlib import Path
from random import Random
from time import perf_counter
import tarfile

from extend23 import check, rename
from global_checker_batch_generate import entry
from global_checker_route import A, B, End
from model import corner_tree, frames, group_actions, moves, play, require, solved, step, undo, witness

PAD=bytes(196)


def priority(s):
    return s[24:]+s[:24]


class Canonical:
    def __init__(self):
        self.group=group_actions()
        self.edge=[(itemgetter(*p[24:36]),c+PAD) for p,c in self.group]
        self.full=[(itemgetter(*p),c+PAD) for p,c in self.group]
        require(len(self.group)==576,'symmetry count')
        require(all(step(c,step(f,p)) in frames for p,c in self.group for f in frames),
                'goal preservation')
        for p,c in self.group:
            turn=rename(p,range(16))
            for m in range(16):
                require(step(c,step(step(solved,moves[m]),p)) ==
                        step(step(c,step(solved,p)),moves[turn[m]]),
                        'symmetry move transport')

    def apply(self,s,g):
        get,c=self.full[g]
        return bytes(get(s)).translate(c)

    def key(self,s):
        # The edge is the first component of priority. Full comparisons are
        # needed only for the minimizers of that component.
        return self._key(s)

    def _key(self,s):
        best=None;indices=[]
        for i,(get,c) in enumerate(self.edge):
            e=bytes(get(s)).translate(c)
            if best is None or e<best:
                best=e;indices=[i]
            elif e==best:
                indices.append(i)
        _,g,k=min((priority(t:=self.apply(s,i)),i,t) for i in indices)
        return k,g

    def brute(self,s):
        _,g,k=min((priority(t:=self.apply(s,i)),i,t) for i in range(len(self.group)))
        return k,g


def seeds(archive,n):
    with tarfile.open(archive,'r:gz') as f:
        stream=f.extractfile('inputs/receipts.tsv')
        for i in range(n):
            t,v,*_=stream.readline().decode().split()
            frame,w=entry(t,v)
            x=play(frames[frame],w)
            require(check(x,undo(w))==frames[frame],'seed replay')
            yield dict(row=i,frame=frame,scramble=list(w),state=x.hex())


def sample_actions(end,budget,rng):
    # Include the short ball and a deterministic sample on either side of
    # the budget boundary. These are candidate domains, not full cosets.
    result={i for i,d in enumerate(end.depth) if d<=2}
    for depth in sorted({max(0,budget-2),max(0,budget-1),budget,budget+1}):
        layer=[i for i,d in enumerate(end.depth) if d==depth]
        result.update(rng.sample(layer,min(24,len(layer))))
    return result


def pilot(archive,n):
    begin=perf_counter();rng=Random(230031)
    can=Canonical();ends={name:End(side) for name,side in [('A',A),('B',B)]}
    seed_rows=list(seeds(archive,n))
    prepared=perf_counter()
    blocks=[]
    # A and B blocks deliberately share boundary points and some same-side
    # blocks. Every root is a genuine continuation of a frozen receipt.
    for seed in seed_rows:
        x=bytes.fromhex(seed['state']);w=seed['scramble'];frame=seed['frame']
        a,b=A[0],B[0]
        for label,side,extra in [('0','A',[]),('1','B',[a]),
                                 ('2','A',[b]),('3','B',[a,b])]:
            path=w+extra
            root=play(frames[frame],path)
            end=ends[side];ids=sample_actions(end,23-len(path),rng)
            # Add boundary points shared with earlier blocks when available.
            for v in [[],[a],[b],[a,b]]:
                if all(m%8 in (A if side=='A' else B) for m in v):
                    p=play(bytes(range(60)),v)
                    ci={q[:24]:i for i,q in enumerate(end.core)}
                    ti={q[24:36]:i for i,q in enumerate(end.trit)}
                    ids.add(81*ci[p[:24]]+ti[p[24:36]])
            blocks.append((f'{seed["row"]:04d}-{label}',side,frame,path,root,sorted(ids)))

    # Store full keys and one replayable best witness across *all* blocks.
    sorted_corners=sorted(corner_tree())
    corner_ids={c:i for i,c in enumerate(sorted_corners)}
    require(len(corner_ids)==11520,'corner index')
    def coordinates(k):
        return k[24:],corner_ids[k[:24]]
    records={};occurrences=[];counts=Counter();sample=[]
    for bid,side,frame,path,root,ids in blocks:
        end=ends[side]
        for i in ids:
            v=end.path(i);y=play(root,v)
            require(len(v)==end.depth[i],'shortest side route')
            key,g=can.key(y)
            counts[bid]+=1
            solution=None
            # The first block withholds its receipts to model a partial producer.
            if len(path)+len(v)<=23 and not bid.endswith('-0'):
                solution=tuple(rename(can.group[g][0],undo(path+v)))
                require(play(key,solution) in frames,'transported witness')
            body,corner=coordinates(key)
            require(key==sorted_corners[corner]+body,'coordinate round trip')
            occurrence=(key,bid,solution)
            occurrences.append(occurrence)
            old=records.get(key)
            witness=(len(solution),solution,bid) if solution is not None else None
            if old is None:
                records[key]=[bid,witness]
            else:
                old[0]=min(old[0],bid)
                if witness is not None and (old[1] is None or witness<old[1]):
                    old[1]=witness
            if len(sample)<48 or rng.randrange(2000)==0:
                require(can.brute(y)==(key,g),'brute canonical control')
                j=rng.randrange(576)
                require(can.key(can.apply(y,j))[0]==key,'orbit invariance control')
                sample.append((y,key))
    # Independent sorted reduction checks ownership and evidence aggregation.
    grouped=defaultdict(list)
    for key,bid,word in occurrences:
        grouped[key].append((bid,word))
    require(set(grouped)==set(records),'partition support')
    for key,rows in grouped.items():
        owner,witness=records[key]
        require(owner==min(b for b,_ in rows),'owner mismatch')
        possible=[(len(w),w,b) for b,w in rows if w is not None]
        require(witness==(min(possible) if possible else None),'evidence mismatch')
    enumerated=perf_counter()
    # Replay all retained witnesses in both independent puzzle models.
    solved_keys=sorted(k for k,(_,w) in records.items() if w is not None)
    for k in solved_keys:
        check(k,records[k][1][1])
    replayed=perf_counter()
    overlap=sum(len(v)>1 for v in grouped.values())
    inherited=sum(w is not None and w[2]!=owner for owner,w in records.values())
    # A repeated list cannot change the idempotent reduction. Reverse order
    # must produce the same owners and the same best witnesses.
    def reduce_rows(items):
        out={}
        for key,bid,word in items:
            owner,best=out.get(key,(bid,None))
            candidate=(len(word),word,bid) if word is not None else None
            if candidate is not None and (best is None or candidate<best):best=candidate
            out[key]=(min(owner,bid),best)
        return out
    require(reduce_rows(occurrences)==reduce_rows(reversed(occurrences))==
            reduce_rows(occurrences+occurrences),'idempotent reverse merge')
    panels=panel_check(can,records,sorted_corners,rng)
    result=dict(timing_seconds=dict(preparation=prepared-begin,
                enumeration=enumerated-prepared,replay=replayed-enumerated,
                panels=perf_counter()-replayed,total=perf_counter()-begin),
                repeated_list_new_keys=0,reverse_merge_equal=True,
                panels=panels,archive_sha256=sha256(archive.read_bytes()).hexdigest(),seeds=seed_rows,
                blocks=[dict(id=b,side=s,frame=f,scramble=w,targets=len(ids))
                        for b,s,f,w,_,ids in blocks],
                occurrences=len(occurrences),unique=len(records),
                repeated_keys=overlap,duplicate_occurrences=len(occurrences)-len(records),
                proven=len(solved_keys),unknown=len(records)-len(solved_keys),
                witness_from_nonowner=inherited,brute_controls=len(sample),
                physical_replays=len(solved_keys),
                scope='Finite sampled domains only; withheld receipts and unknowns are not exclusions.')
    return result,records,occurrences


def shard(body,n=32):
    return int.from_bytes(sha256(b'FTO-target-body-v1\0'+body).digest()[:8],'big')%n


def panel_check(can,records,corners,rng):
    # The independent panel is selected without consulting producer keys.
    independent=[];seen=set()
    while len(independent)<32:
        path=[rng.randrange(16) for _ in range(40)]
        k,_=can.key(play(solved,path));body=k[24:]
        if body not in seen:
            # Pure-corner generators construct an arbitrary corner row while
            # leaving this body's sites unchanged.
            if len(independent)<4:
                corner=rng.choice(corners)
                w=witness(path,corner)
                require(play(solved,w)==corner+play(solved,path)[24:],
                        'independent body legality')
            seen.add(body);independent.append(body)
    by_body=defaultdict(set)
    for k in records:
        by_body[k[24:]].add(k[:24])
    occupied=sorted(by_body)
    require(len(occupied)>=32,'not enough producer bodies')
    selected=rng.sample(occupied,32)
    def probe(bodies):
        hits=0;targets=0;body_hits=0;full_targets=0;full_hits=0;full_proven=0
        for body in bodies:
            # Only symmetries fixing the canonical body can change its corner.
            stabilizer=[i for i in range(576) if can.apply(corners[0]+body,i)[24:]==body]
            require(stabilizer,'body stabilizer')
            tested=set()
            for corner in rng.sample(corners, min(len(corners),512)):
                x=corner+body
                c=min(can.apply(x,i)[:24] for i in stabilizer)
                tested.add(c)
                if len(tested)==256:break
            require(len(tested)==256,'distinct corner probes')
            body_hits+=body in by_body
            hits+=len(tested & by_body.get(body,set()))
            targets+=len(tested)
            if len(stabilizer)==1:
                all_corners=set(corners)
            else:
                all_corners={min(can.apply(c+body,i)[:24] for i in stabilizer)
                             for c in corners}
            require(tested<=all_corners,'corner partition')
            for c in rng.sample(sorted(all_corners),3):
                require(can.key(c+body)[0]==c+body,'canonical corner control')
            full_targets+=len(all_corners)
            full_hits+=len(all_corners & by_body.get(body,set()))
            full_proven+=sum(records[c+body][1] is not None
                             for c in all_corners & by_body.get(body,set()))
        return dict(bodies=len(bodies),targets=targets,occupied_bodies=body_hits,hits=hits,
                    complete_corner_targets=full_targets,complete_corner_hits=full_hits,
                    complete_corner_proven=full_proven)
    a,b=probe(independent),probe(selected)
    # Positive controls are separate from the unbiased corner draws above.
    controls=sum((min(by_body[body])+body) in records for body in selected)
    require(controls==32,'occupied body controls')
    return dict(independent_random_walk_bodies=a,producer_selected_bodies=b,
                known_occupied_controls=controls,
                note='Random walks are independent of producers but not proven uniform; no global estimate.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--seeds',type=int,default=2)
    a=p.parse_args();require(1<=a.seeds<=4,'bounded seed count')
    a.output.mkdir(parents=True,exist_ok=False)
    result,records,occurrences=pilot(a.archive,a.seeds)
    corner_ids={c:i for i,c in enumerate(sorted(corner_tree()))}
    rows=[]
    for k,(owner,w) in sorted(records.items(),key=lambda x:priority(x[0])):
        rows.append('\t'.join((str(shard(k[24:])),k[24:].hex(),str(corner_ids[k[:24]]),owner,'proven' if w else 'unknown',
                               w[2] if w else '-', ''.join(format(m,'x') for m in w[1]) if w else '-')))
    data=('\n'.join(rows)+'\n').encode()
    (a.output/'ownership.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
    source_rows=[]
    for k,b,w in sorted(occurrences,key=lambda r:(r[1],priority(r[0]))):
        source_rows.append('\t'.join((b,k[24:].hex(),str(corner_ids[k[:24]]),
                                    ''.join(format(m,'x') for m in w) if w is not None else '-'))+'\n')
    source_data=''.join(source_rows).encode()
    (a.output/'source-lists.tsv.gz').write_bytes(gzip.compress(source_data,mtime=0))
    result['source_lists_uncompressed_sha256']=sha256(source_data).hexdigest()
    result['ownership_uncompressed_sha256']=sha256(data).hexdigest()
    (a.output/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('seeds','blocks')},indent=2))


if __name__=='__main__':
    main()
