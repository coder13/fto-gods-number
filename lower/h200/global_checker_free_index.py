"""Random-access canonical target indices over the free-edge portion only.

Nonfree edges require the stabilizer-aware scheduler. Integers are arbitrary
precision; do not store full target indices in a 64-bit column.
"""
import argparse
from collections import Counter
from functools import cached_property
from math import factorial
from pathlib import Path
from random import Random
import json

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_target_shards import NC, N, body_at, group_check
from global_checker_target_ownership import Canonical
from global_checker_target_schedule import load_edges
from model import corner_tree, parity, require, solved

PAIRS = N*N
PER_EDGE = PAIRS*NC


def colour_rank(values):
    """Inverse of the project's lexicographic balanced-colour unrank."""
    require(len(values)==12 and sorted(Counter(values).values())==[3]*4,
            'balanced colour row')
    counts=[3]*4
    rank=0
    for pos,c in enumerate(values):
        require(0<=c<4 and counts[c]>0,'colour')
        for smaller in range(c):
            if counts[smaller]:
                counts[smaller]-=1
                ways=factorial(11-pos)
                for n in counts: ways//=factorial(n)
                rank+=ways
                counts[smaller]+=1
        counts[c]-=1
    require(not any(counts) and 0<=rank<N,'colour rank')
    return rank


def centre_pair(body):
    require(len(body)==36,'body size')
    ranks=[]
    for sites in (AS,BS):
        colours=sorted({solved[i] for i in sites})
        row=[colours.index(body[i-24]) for i in sites]
        ranks.append(colour_rank(row))
    return ranks[0]*N+ranks[1]


class FreeIndex:
    def __init__(self,edge_path):
        group_check()
        self.edges=[edge for edge,h in load_edges(edge_path) if h==1]
        require(len(self.edges)==414834,'free edge count')
        self.edge_ids={e:i for i,e in enumerate(self.edges)}
        self.corners=sorted(corner_tree())
        require(len(self.corners)==NC,'corner count')
        self.corner_ids={c:i for i,c in enumerate(self.corners)}
        self.total=len(self.edges)*PER_EDGE

    @cached_property
    def canonical(self):
        return Canonical()

    def decode(self,index):
        require(0<=index<self.total,'target index range')
        e,rem=divmod(index,PER_EDGE)
        pair,c=divmod(rem,NC)
        return self.corners[c]+body_at(self.edges[e],pair)

    def encode(self,state,canonicalize=True):
        require(len(state)==60,'state size')
        if canonicalize:
            state,_=self.canonical.key(state)
        edge=state[24:36]
        require(edge in self.edge_ids,'nonfree or noncanonical edge')
        require(state[:24] in self.corner_ids,'corner')
        pair=centre_pair(state[24:])
        require(body_at(edge,pair)==state[24:],'centre layout')
        return (self.edge_ids[edge]*PAIRS+pair)*NC+self.corner_ids[state[:24]]

    def validate(self,state):
        """Check membership in the fixed-frame legal product domain."""
        require(len(state)==60 and state[:24] in self.corner_ids,'corner domain')
        edge=state[24:36]
        require(sorted(edge)==list(range(24,36)) and parity(edge)==0,'edge domain')
        pair=centre_pair(state[24:])
        require(body_at(edge,pair)==state[24:],'centre domain')

    def body_owner(self,index,workers):
        require(0<=index<self.total and workers>0,'owner range')
        return (index//NC)%workers


def controls(index):
    rng=Random(230023)
    ids=[0,NC-1,NC,PER_EDGE-1,PER_EDGE,index.total-1]
    ids+= [rng.randrange(index.total) for _ in range(128)]
    for i in ids:
        state=index.decode(i)
        require(index.encode(state,False)==i,'round trip')
        require(index.body_owner(i,32)==(i//NC)%32,'body ownership')
    # Exercise actual full-state symmetry transport, including a nontrivial frame.
    for i in ids[:6]+ids[-6:]:
        state=index.decode(i)
        g=rng.randrange(576)
        image=index.canonical.apply(state,g)
        require(index.encode(image)==i,'symmetry invariance')
    # Independent check of the complete colour-rank interval.
    from global_checker_target_shards import unrank
    for rank in range(N):
        require(colour_rank(unrank(rank))==rank,'balanced rank inverse')
    return dict(round_trips=len(ids),symmetry_controls=12,colour_ranks=N,
                free_edges=len(index.edges),targets=index.total,
                excluded='nonfree edges require stabilizer-aware scheduling')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edges',type=Path)
    p.add_argument('--index',type=int)
    p.add_argument('--state')
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    index=FreeIndex(a.edges)
    if a.check: print(json.dumps(controls(index),indent=2))
    elif a.index is not None: print(index.decode(a.index).hex())
    elif a.state is not None: print(index.encode(bytes.fromhex(a.state)))
    else: p.error('choose --check, --index or --state')


if __name__=='__main__': main()
