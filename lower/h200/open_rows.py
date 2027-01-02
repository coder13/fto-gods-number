"""Export an axis_check input for unresolved orbits of one search body."""
import argparse
from pathlib import Path
from positive import convert, stickers32
from run import read, receipt, check_receipt, parse
from screen import orbits
from model import solved, play, require, step, witness


def export(dirs):
    base=read(dirs[0]/'plan.json')['base']
    root=play(solved,parse(base))
    hits=set()
    for d in dirs:
        p=read(d/'plan.json')
        require(p['base']==base and p['depth']<=23,'wrong search')
        for i in range(p['shards']):
            path=receipt(d,i)
            if path.exists():
                hits.update(check_receipt(p,i,read(path),root))
    turns={convert.move(k):v for k,v in stickers32.moves().items()}
    for group in sorted(orbits(base),key=lambda g:(len(g),min(g))):
        if group & hits:
            continue
        corner=bytes.fromhex(min(group))
        raw=stickers32.SOLVED
        for m in witness(parse(base),corner):
            raw=step(raw,turns[m])
        require(convert.project(raw)==corner+root[24:],'projection')
        for r in stickers32.frames():
            y=step(raw,r)
            if convert.project(y)[:4]==solved[:4]:
                print(''.join(map(str,y)),len(group),corner.hex(),root[24:].hex())
                break
        else:
            raise ValueError('no standard frame')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directories',type=Path,nargs='+')
    export(ap.parse_args().directories)
