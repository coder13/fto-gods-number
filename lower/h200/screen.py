"""Track possible witnesses from consecutive searches on the mixed body.

Only use this for screening. The input plans may be archived or partial.
A recorded solution rules out the corresponding corner for this budget.
A missing solution does not certify a lower bound.
"""
from collections import Counter
from pathlib import Path
import argparse
from compare import ArchivedPlan
from model import close_corners, corner_tree, play, solved, require
from run import check_receipt, parse, read, receipt
from symmetric import make


def orbits(base):
    remaining = {x.hex() for x in corner_tree()}
    result = []
    while remaining:
        orbit = close_corners(base,{min(remaining)})
        require(orbit <= remaining, 'orbit overlap')
        remaining -= orbit
        result.append(orbit)
    return result


def screen(dirs):
    base = make()
    root = play(solved,parse(base))
    groups = orbits(base)
    print('corner orbits',len(groups),'sizes',sorted(Counter(map(len,groups)).items()))
    index = {k:i for i,g in enumerate(groups) for k in g}
    ruled = set()
    last = 0
    for path in dirs:
        p = ArchivedPlan(read(path/'plan.json'))
        require(p['base']==base and p['depth']>=last, 'wrong base or decreasing depth')
        last = p['depth']
        found = set()
        done = 0
        for i in range(p['shards']):
            f = receipt(path,i)
            if not f.exists():
                continue
            hits = check_receipt(p,i,read(f),root)
            done += 1
            found.update(index[k] for k in hits)
        if done == p['shards']:
            require(ruled <= found, 'missing earlier hits')
        ruled |= found
        left = [len(g) for i,g in enumerate(groups) if i not in ruled]
        print('through',last,'shards',done,'of',p['shards'],'unresolved corners',sum(left),
              'orbits',len(left),'sizes',sorted(Counter(left).items()))


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directories',type=Path,nargs='+')
    screen(ap.parse_args().directories)
