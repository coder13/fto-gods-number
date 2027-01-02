"""Compare same-body jobs by replaying their positive solutions.

A deeper search may find additional words for each key. It must retain
every earlier hit. This check makes no claim about excluded words.
"""
from collections import Counter
from pathlib import Path
import sys

from run import (check_receipt, encode, parse, play, read, receipt, require,
                 sha, solved)
from model import close_corners, corner_tree, stabilizer, step, identity, moves, frames
from symmetric import make


class ArchivedPlan(dict):
    # The pre-pair worker had no pair field. Preserve its exact JSON digest.
    def __missing__(self, key):
        if key == 'pair' and self['schema'] == 'corner-batch-2':
            return False
        raise KeyError(key)


def audit(path, base):
    p = ArchivedPlan(read(path/'plan.json'))
    require(p['base']==base and p['orbit'], 'unexpected starting body')
    root = play(solved,parse(base))
    actions = []
    for perm, colors in stabilizer(base)[0]:
        inv = bytes(perm.index(i) for i in identity)
        turns = [moves.index(step(inv,step(m,perm))) for m in moves]
        actions.append((perm, colors, turns))
    lengths = {}
    for i in range(p['shards']):
        rec = read(receipt(path,i))
        hits = check_receipt(p,i,rec,root)
        for row,(f,word) in hits.items():
            x = bytes.fromhex(row)+root[24:]
            w = parse(word)
            for perm,colors,turns in actions:
                y = step(colors,step(x,perm))
                require(y[24:]==root[24:] and y[:24] in corner_tree(), 'bad image')
                dest = play(y,[turns[m] for m in w])
                require(dest in frames and dest==step(colors,step(frames[f],perm)), 'image replay')
                lengths[y[:24].hex()] = min(lengths.get(y[:24].hex(),99),len(w))
    require(len(close_corners(base,lengths))==len(lengths), 'incomplete images')
    print(path.name,'depth',p['depth'],'shards',p['shards'],'rows',len(lengths),
          'lengths',sorted(Counter(lengths.values()).items()),'row digest',sha(encode(sorted(lengths))))
    return p['depth'],lengths


def main(paths):
    base = make()
    previous = {}
    for d,current in sorted((audit(p,base) for p in paths),key=lambda pair:pair[0]):
        for k,dist in previous.items():
            require({x:n for x,n in current.items() if n<=k} == dist, 'coverage disagreement')
        previous[d] = current
    print('All earlier covered sets and minimum reported lengths agree.')


if __name__ == '__main__':
    require(len(sys.argv)>=3,'pass at least two job directories')
    main(list(map(Path,sys.argv[1:])))
