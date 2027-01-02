"""Export unresolved symmetry representatives for a positive-only 23-turn probe.
Run from the full repo. A miss is never taken as an exclusion.
"""
from pathlib import Path
import argparse
import sys
from screen import orbits
from symmetric import make
from model import ROOT, frames, play, require, solved, step, witness
from run import check_receipt, parse, read, receipt
sys.path.insert(0,str(ROOT/'upper'))
import convert
import stickers32


def known_hits(dirs, extra):
    base = make()
    root = play(solved,parse(base))
    hits = set()
    for inputs,tsv in extra:
        hits.update(verify(inputs,tsv,quiet=True))
    for path in dirs:
        p = read(path/'plan.json')
        require(p['base']==base and p['depth']<=23, 'wrong plan')
        for i in range(p['shards']):
            f = receipt(path,i)
            if f.exists():
                hits.update(check_receipt(p,i,read(f),root))
    return hits


def export(dirs, extra):
    hits = known_hits(dirs, extra)
    base = make()
    root = play(solved,parse(base))
    turns = {convert.move(name):p for name,p in stickers32.moves().items()}
    for group in sorted(orbits(base),key=lambda g:(len(g),min(g))):
        if group & hits:
            continue
        c = bytes.fromhex(min(group))
        raw = stickers32.SOLVED
        for m in witness(parse(base),c):
            raw = step(raw,turns[m])
        require(convert.project(raw)==c+root[24:], 'geometric conversion')
        for rot in stickers32.frames():
            y = step(raw,rot)
            if convert.project(y)[:4]==solved[:4]:
                print(''.join(map(str,y)),len(group),c.hex())
                break
        else:
            raise ValueError('no corner frame')


def verify(inputs,tsv,quiet=False):
    targets = {line.split()[0]:line.split()[1:] for line in inputs.read_text().splitlines()}
    require(len(targets)==len(inputs.read_text().splitlines()), 'duplicate inputs')
    base = make()
    body = play(solved,parse(base))[24:]
    sizes = {min(g):len(g) for g in orbits(base)}
    verified = set()
    turns = stickers32.moves()
    rots = list(stickers32.frames())
    goals = {step(stickers32.SOLVED,p) for p in rots}
    for line in tsv.read_text().splitlines():
        raw,word = line.split('\t')
        size,corner = targets.pop(raw)
        require(sizes.get(corner)==int(size) and corner not in verified, 'wrong orbit')
        start = bytes(map(int,raw))
        require(len(start)==72 and max(start)<8, 'sticker encoding')
        require(bytes.fromhex(corner)+body in {convert.project(step(start,p)) for p in rots},
                'start mismatch')
        y = start
        for m in word.split():
            y = step(y,turns[m])
        s,w,r = convert.record(line)
        require(y in goals and len(w)<=23 and play(s.to_bytes(60,'little'),w)==frames[r],
                'positive solution failed')
        verified.add(corner)
        if not quiet:
            print('verified',corner,size,len(w))
    if not quiet:
        print('unresolved representatives',len(targets))
    return verified


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verify',action='store_true')
    p.add_argument('--extra',nargs=2,action='append',default=[],type=Path)
    p.add_argument('paths',nargs='+',type=Path)
    require(__debug__, 'run with Python assertions enabled')
    a = p.parse_args()
    if a.verify:
        verify(*a.paths)
    else:
        export(a.paths,a.extra)
