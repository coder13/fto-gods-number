"""Sparse target addresses for edges with nontrivial stabilizers.

Unlike the free index, not every raw address is canonical. Decode rejects
noncanonical addresses. A complete schedule visits canonical bodies and
then the corner orbits of their full body stabilizer.
"""
import argparse
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

from global_checker_free_index import FreeIndex, NC, N, PAIRS, centre_pair
from global_checker_target_schedule import load_edges
from global_checker_target_shards import body_at
from model import require, solved


class NonfreeIndex:
    def __init__(self,free,edge_path):
        self.free=free
        self.edges=[(e,h) for e,h in load_edges(edge_path) if h>1]
        require(len(self.edges)==2054,'nonfree edge count')
        self.ids={e:i for i,(e,_) in enumerate(self.edges)}
        self.total_raw=len(self.edges)*PAIRS*NC

    def encode(self,state,canonicalize=True):
        can=self.free.canonical
        if canonicalize: state=can.key(state)[0]
        self.free.validate(state)
        require(state[24:36] in self.ids,'not a nonfree edge')
        require(can.key(state)[0]==state,'noncanonical target')
        e=self.ids[state[24:36]]
        return (e*PAIRS+centre_pair(state[24:]))*NC+self.free.corner_ids[state[:24]]

    def decode(self,i):
        require(0<=i<self.total_raw,'nonfree address range')
        ep,c=divmod(i,NC)
        e,pair=divmod(ep,PAIRS)
        state=self.free.corners[c]+body_at(self.edges[e][0],pair)
        require(self.free.canonical.key(state)[0]==state,'noncanonical address')
        return state

    def body_owner(self,i,workers):
        require(0<=i<self.total_raw and workers>0,'nonfree owner range')
        return (i//NC)%workers

    @cache
    def edge_stabilizer(self,edge_index):
        edge,h=self.edges[edge_index]
        probe=solved[:24]+edge+solved[36:]
        result=tuple(i for i,(get,col) in enumerate(self.free.canonical.edge)
                     if bytes(get(probe)).translate(col)==edge)
        require(len(result)==h,'edge stabilizer')
        return result

    def body(self,edge_index,pair):
        """Return a canonical body and its stabilizer, or None."""
        require(0<=edge_index<len(self.edges) and 0<=pair<PAIRS,'body range')
        can=self.free.canonical
        edge,_=self.edges[edge_index]
        b=body_at(edge,pair)
        probe=solved[:24]+b
        edge_stab=self.edge_stabilizer(edge_index)
        images=[can.apply(probe,g)[24:] for g in edge_stab]
        if b!=min(images): return None
        return b,[g for g,x in zip(edge_stab,images) if x==b]

    def corners(self,body,stabilizer):
        """Yield (least corner index, corner orbit size) exactly once."""
        can=self.free.canonical
        seen=set()
        for i,c in enumerate(self.free.corners):
            if i in seen: continue
            orbit={self.free.corner_ids[can.apply(c+body,g)[:24]] for g in stabilizer}
            require(min(orbit)==i and not seen&orbit,'corner partition')
            seen.update(orbit)
            yield i,len(orbit)
        require(len(seen)==NC,'corner partition completeness')

    def targets(self,start,stop,worker=0,workers=1):
        """Stream canonical addresses in a half-open raw body range."""
        require(0<=start<=stop<=len(self.edges)*PAIRS and
                0<=worker<workers,'schedule range')
        for raw_body in range(start,stop):
            if raw_body%workers!=worker: continue
            e,pair=divmod(raw_body,PAIRS)
            result=self.body(e,pair)
            if result is None: continue
            body,stab=result
            for c,n in self.corners(body,stab):
                yield raw_body*NC+c,(576//len(stab))*n


def controls(index):
    rng=Random(2302054)
    checks=0
    for e in [0,len(index.edges)-1]+rng.sample(range(len(index.edges)),12):
        for pair in [0,PAIRS-1,rng.randrange(PAIRS)]:
            state=index.free.corners[rng.randrange(NC)]+body_at(index.edges[e][0],pair)
            key=index.free.canonical.key(state)[0]
            i=index.encode(state)
            require(index.decode(i)==key and index.encode(key,False)==i,'round trip')
            g=rng.randrange(576)
            require(index.encode(index.free.canonical.apply(state,g))==i,'symmetry')
            require(index.body_owner(i,32)==(i//NC)%32,'ownership')
            checks+=1
    # Exhaust the corner partition for a highly symmetric canonical body.
    key=index.free.canonical.key(solved)[0]
    e=index.ids[key[24:36]]
    pair=centre_pair(key[24:])
    b,stab=index.body(e,pair)
    orbits=list(index.corners(b,stab))
    require(sum(n for _,n in orbits)==NC,'corner mass')
    scheduled=list(index.targets(e*PAIRS+pair,e*PAIRS+pair+1))
    require(len(scheduled)==len(orbits) and
            sum(m for _,m in scheduled)==(576//len(stab))*NC,'scheduled mass')
    require({i//NC for i,_ in scheduled}=={e*PAIRS+pair},'scheduled body')
    for c,_ in orbits:
        i=(e*PAIRS+pair)*NC+c
        require(index.encode(index.decode(i),False)==i,'canonical corner address')
    start=e*PAIRS+pair
    all_targets=dict(index.targets(start,start+1))
    left=dict(index.targets(start,start+1,0,2))
    right=dict(index.targets(start,start+1,1,2))
    require(not (left.keys() & right.keys()) and left|right==all_targets,
            'worker partition')
    nonrep=next(c for c in range(NC) if c not in {i for i,_ in orbits})
    try:
        index.decode(start*NC+nonrep)
    except ValueError:
        pass
    else:
        raise AssertionError('noncanonical address accepted')
    return dict(nonfree_edges=len(index.edges),round_trips=checks,
                solved_body_stabilizer=len(stab),solved_body_corner_classes=len(orbits),
                raw_address_space=index.total_raw,
                scope='Sparse addresses; noncanonical raw addresses are rejected.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edges',type=Path)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--check',action='store_true')
    group.add_argument('--index',type=int)
    group.add_argument('--state')
    group.add_argument('--range',type=int,nargs=2,metavar=('START','STOP'),
                       help='half-open raw body range to stream')
    p.add_argument('--worker',type=int,default=0)
    p.add_argument('--workers',type=int,default=1)
    a=p.parse_args()
    idx=NonfreeIndex(FreeIndex(a.edges),a.edges)
    if a.check: print(json.dumps(controls(idx),indent=2))
    elif a.index is not None: print(idx.decode(a.index).hex())
    elif a.state is not None: print(idx.encode(bytes.fromhex(a.state)))
    else:
        digest=sha256();count=mass=0
        for address,m in idx.targets(*a.range,a.worker,a.workers):
            line=f'{address}\t{m}\n'
            sys.stdout.write(line);digest.update(line.encode());count+=1;mass+=m
        print(json.dumps(dict(targets=count,raw_state_mass=mass,sha256=digest.hexdigest(),
                              body_range=a.range,worker=a.worker,workers=a.workers)),
              file=sys.stderr)


if __name__=='__main__': main()
