"""Build inputs for a disjoint full-puzzle audit from archived positive solutions."""
import argparse
import gzip
import json
from pathlib import Path
from conditional_verify import NEW_WORD
from extend23 import (check, search, FIXTURE, read_parents, read_bank, order_six,
                      fmt, parse, play, solved, undo)
from model import tables, group_actions, frames, moves, corner_tree, require
from six_generic_witnesses import samples

R=Path(__file__).resolve().parent/'results'


def records():
    parents=list(order_six())
    for _,u in parents:
        yield play(solved,u),undo(u)
    row,=[v for v in json.loads((R.parent/'conditional_min_ties.json').read_text()) if not v['selected']]
    yield bytes.fromhex(row['state']),parse(NEW_WORD)
    yield from samples().items()
    yield None
    for group,name in [(parents,'six-bank.tsv'),(list(read_parents(FIXTURE/'parents.tsv')),'bank.tsv')]:
        bank=list(read_bank(FIXTURE/name))
        yield from bank
        _,closed,_=search(group,bank)
        for case,w in closed:
            yield case.x,w
    for name in ('global-gate-bank.tsv','global-gate-peak-bank.tsv','global-inverse-extra.tsv'):
        yield from read_bank(R/name)
    from global_palette_verify import examples
    for _,rows in examples():
        for _,_,_,x,w,_,_ in rows:
            # The native inverse pass reconstructs the other endpoint.
            yield x,w


def setup(dest):
    tables()
    corners=sorted(corner_tree())
    require(len(corners)==11520,'corners')
    with (dest/'model').open('wb') as output:
        for a in [solved,*moves,*frames,*corners]:
            output.write(a)
        for p,c in group_actions():
            output.write(p+c)
    with (dest/'individual.tsv').open('w') as f:
        for v in records():
            if v is None:
                print('END',file=f)
                continue
            x,w=v
            check(x,w)
            print(x.hex(),fmt(w),file=f)
        print('END',file=f)


def feed(source,dest):
    lines=(source/'feed.tsv').read_text().splitlines()
    require(len(lines)==1449,'feed count')
    with (dest/'complete.txt').open('wb') as f:
        for n,line in enumerate(lines[1:]):
            i,path,body=line.split()
            require(int(i)==n and path==f'{n}.txt.gz','feed sequence')
            raw=gzip.decompress((source/path).read_bytes())
            require(raw.startswith(b'FTO1 '+body.encode()+b'\n') and raw.count(b'\n')==11521 and
                    len(bytes.fromhex(body))==36 and raw.endswith(b'\n'),'feed format')
            f.write(raw)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('source',type=Path)
    a.add_argument('dest',type=Path)
    args=a.parse_args()
    args.dest.mkdir()
    feed(args.source,args.dest)
    setup(args.dest)
