"""Rebuild the two-checkerboard counters and replay representative long solutions."""
import argparse
import json
import os
from pathlib import Path
from random import Random
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_cells import ROOT, recover, require
from global_checker_blocks import summary, end_counts
from global_checker_route import A, B, End, Route
from model import allow, moves, play, rotations, solved, step


def reference(tag):
    return (ROOT/f'global-checker-{tag}.txt').read_bytes()


def compare(d, name, options, tests):
    exe = d/name
    run([os.environ.get('CXX','c++'), '-std=c++17','-O3','-march=native','-pthread',
         *options,str(ROOT.parent/f'global_checker_{name}.cpp'),'-o',str(exe)],check=True)
    for args,tag in tests:
        out = run([str(exe), *args.split()], input=solved+b''.join(moves+rotations),
                  check=True,capture_output=True)
        require(out.stdout == reference(tag), f'{name} {args} regression')
        print('matched',tag,name,args,options,flush=True)


def prefixes():
    # Independent normal-path DP, state = last face and whether the
    # most recent axis block is a double. A double cannot end an entry.
    costs = [1]
    current = {(i,False):1 for i in range(16)}
    commute = [[step(x,y)==step(y,x) for y in moves] for x in moves]
    for _ in range(23):
        costs.append(sum(n for (m,dbl),n in current.items() if m%8 in A and not dbl))
        nxt = {}
        for (m,_),n in current.items():
            for j in range(16):
                if allow[16*m+j]:
                    k = (j,commute[m][j])
                    nxt[k] = nxt.get(k,0)+n
        current = nxt
    require(costs==end_counts(23),'normal entry recurrence')


def shift_products():
    # Independent of the C++ corner and edge numbering. Inverse is
    # length preserving, so enumerate F(a)*F(b) on 60-site arrays.
    # Composition of pullbacks is byte translation on the right input.
    side = End(B)
    parts = [[] for _ in range(12)]
    for i,n in enumerate(side.depth):
        if n>8:
            c,t = divmod(i,81)
            parts[n].append(step(side.core[c],side.trit[t]))
    rng = Random(1972)
    for row in parts:
        rng.shuffle(row)
    for a,b,want in [(10,10,932975),(10,9,879516),(10,8,6900),(9,9,63732),(9,8,0)]:
        products = set()
        tested = 0
        left = sum(parts[a+1:][::-1],[])
        right = sum(parts[b+1:],[])
        for p in left:
            table = p+bytes(196)
            products.update(v.translate(table) for v in right)
            tested += 1
            if len(products)==933120:
                break
        require(933120-len(products)==want,'permutation product count')
        print('full-site products',a,b,'tested',tested,'covering',want,flush=True)


def replay():
    route = Route()
    rng = Random(8512)
    count = 0
    long = 0
    # Use native solves of varying costs. In particular every case
    # with d=8 and a=4 goes through a complete 12+11 block.
    for d in [0,2,3,4,5,6,7,8]:
        for z in range(4):
            middle = [rng.choice(B)] if d else []
            while len(middle)<d:
                choices = [m for m in range(16) if allow[16*middle[-1]+m]
                           and (len(middle)<d-1 or m%8 in A)]
                middle.append(rng.choice(choices))
            n = min(11,12-d+z)
            k = min(11,23-d-n)
            u = route.left.path(route.left.depth.index(n))
            v = route.right.path(route.right.depth.index(k))
            anchor = play(solved,u+middle)
            target = play(anchor,v)
            key = route.block(anchor)
            for r in rotations:
                x = step(target,r)
                require(route.block(x)==key,'block mismatch')
                hits = list(route.solutions(x,middle))
                require(any(p==u+middle and len(w)==n+d+k for w,p in hits),'lost solution')
                count += 1
                long += int(n+d+k==23)
    require(not list(route.solutions(play(solved,[0]),[],budget=0)), 'over budget')
    require(route.block(solved)!=route.block(play(solved,[0])), 'different block')
    print('checked in both models',count,'of length 23',long,flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true',help='also rerun depth 7/8 and both triple tests')
    parser.add_argument('--direct',action='store_true',help='also rerun the slower pair and middle controls')
    parser.add_argument('--products-only',action='store_true',help='cross-check pairs on 60 sites and exit')
    args = parser.parse_args()
    if args.products_only:
        shift_products()
        return
    prefixes()
    replay()
    require(recover(ROOT/'global-checker-eight.txt') ==
            json.loads((ROOT/'global-checker-eight.json').read_text()), 'price regression')
    require(summary() == json.loads((ROOT/'global-checker-blocks.json').read_text()),'blocks')
    with TemporaryDirectory() as temp:
        d = Path(temp)
        wrong = d/'changed'
        wrong.write_bytes(reference('eight').replace(b'1954697907648',b'1954697907649'))
        try:
            recover(wrong,ROOT/'global-checker-eight.txt')
        except ValueError as problem:
            require(str(problem)=='enumeration variants differ','wrong rejection')
        else:
            raise ValueError('changed key count accepted')
        cells = [('4 --fast --all-checks','four')]
        if args.full:
            cells += [('7 --fast','seven'),('8 --fast','eight')]
        if args.direct:
            cells += [('7','seven'),('8','eight')]
        compare(d,'cells',['-DCELLS_SCALAR'],[('4 --all-checks','four')])
        compare(d,'cells',[],cells)
        pairs = [('', 'pairs')]
        if args.direct:
            pairs.append(('--direct','pairs'))
        compare(d,'pairs',[],pairs)
        if args.full:
            compare(d,'three',[],[('','three'),('927481','three-check')])
    print('all requested checks passed')


if __name__=='__main__':
    main()
