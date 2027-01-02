"""Measure indexed incidence queries against direct relative-action checks."""
import argparse
from collections import Counter
import json
from random import Random
from time import perf_counter

from family_wave_mixed_incidence_index import Index
from family_wave_mixed_incidence_verify import relative_actions, mul
from model import play, require, solved


def run(path,n,control):
    t=perf_counter();idx=Index(path);load=perf_counter()-t
    rng=Random(772153)
    t=perf_counter()
    states=[play(solved,[rng.randrange(16) for _ in range(64)]) for _ in range(n)]
    generation=perf_counter()-t
    t=perf_counter()
    matches=[idx.matches(x) for x in states]
    query=perf_counter()-t
    t=perf_counter();actions=relative_actions();setup=perf_counter()-t
    t=perf_counter()
    for x,m in zip(states[:control],matches[:control],strict=True):
        direct=sum(mul(x,h)==x for h in actions)
        require(direct==len(m),'direct count mismatch')
    direct_time=perf_counter()-t
    from family_wave_mixed_incidence_index import check
    t=perf_counter();hist=check(idx,states);physical=perf_counter()-t
    return dict(states=n,controls=control,distribution=hist,load_seconds=load,
                generation_seconds=generation,index_query_seconds=query,
                direct_setup_seconds=setup,direct_control_seconds=direct_time,
                physical_replay_seconds=physical)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('index')
    p.add_argument('--states',type=int,default=4096)
    p.add_argument('--controls',type=int,default=128)
    a=p.parse_args();require(0<a.controls<=a.states,'size')
    print(json.dumps(run(a.index,a.states,a.controls),indent=2))
