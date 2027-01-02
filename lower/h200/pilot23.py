"""Screen the mixed body for short solutions. Never infer exclusions from a pilot."""
import argparse
from pathlib import Path
from random import Random
from positive import known_hits
from model import play, require, solved
from run import parse, read, validate, worker, seconds, prefix_count
from screen import orbits
from symmetric import make


def schedule(p, rounds):
    n = len(seconds(p['base']))
    width, rem = divmod(p['shards'], n)
    require(not rem and 0 < rounds <= width, 'invalid sample size')
    rng = Random(23001)
    columns = [rng.sample(range(i*width,(i+1)*width),rounds) for i in range(n)]
    return [i for row in zip(*columns) for i in row]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dir',type=Path)
    ap.add_argument('--prior',nargs='+',type=Path,default=[])
    ap.add_argument('--extra',nargs=2,type=Path,action='append',default=[])
    ap.add_argument('--engine',type=Path,required=True)
    ap.add_argument('--rounds',type=int,default=48)
    ap.add_argument('--dry-run',action='store_true')
    a = ap.parse_args()
    a.replay = False
    p = read(a.dir/'plan.json')
    validate(p)
    require(__debug__ and p['base']==make() and p['pair'] and p['depth']==23
            and prefix_count(p)==p['shards'], 'expected one prefix per shard')
    order = schedule(p,a.rounds)
    hits = known_hits(a.prior+[a.dir],a.extra)
    groups = [g for g in orbits(p['base']) if not g & hits]
    print('sample',len(order),'initial unresolved orbits',len(groups),flush=True)

    def update(i,rec):
        before = len(groups)
        groups[:] = [g for g in groups if g.isdisjoint(rec['hits'])]
        if len(groups)!=before:
            print('shard',i,'unresolved orbits',len(groups),flush=True)
        return bool(groups)

    if groups and not a.dry_run:
        worker(a,p,play(solved,parse(p['base'])),order,update)
    print('screen only, unresolved representatives',sorted(map(min,groups)),flush=True)


if __name__=='__main__':
    main()
