"""Bounded target-owned A≤4/B/B/A/B/A search in the literal frame.

Runs one single-threaded C++ head join, then independently reconstructs
and replays each full A-tail through the existing Shell table. No symmetry
transport or unrestricted solve is attempted.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import tempfile
import time

from corner_prefix_supply import HERE, SHIFT, B, solved, play, moves
from physical_tail_match import Shell, TIPS, RINGS


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--targets', type=Path, required=True)
    ap.add_argument('--witnesses', type=Path, required=True)
    args = ap.parse_args()
    start = time.monotonic()
    shell = Shell()
    targets = []
    for line in args.targets.read_text().splitlines():
        ident,hx,stab,depth = line.split()
        state = bytes.fromhex(hx)
        assert len(state) == 60
        targets.append((ident,state,int(stab),int(depth)))
    assert len({i for i,_,_,_ in targets}) == len(targets)
    assert all(not i.startswith('control-') for i,_,_,_ in targets)
    # Independent planted controls exercise both physical joins and prices.
    rng = random.Random(20270102)
    controls = []
    for i in range(32):
        pre = tuple(rng.choice(SHIFT) for _ in range(rng.randrange(5)))
        mid = (rng.choice(B),rng.choice(B),rng.choice(SHIFT),rng.choice(B))
        tail = tuple(rng.choice(SHIFT) for _ in range(rng.randrange(12)))
        controls.append((f'control-{i}',play(solved,pre+mid+tail),0,0))
    prefixes = []
    for n in range(5):
        for word in product(SHIFT,repeat=n):
            prefixes.append((word,play(solved,word)))
    assert len(prefixes) == 4681
    with tempfile.TemporaryDirectory(prefix='fto-target-heads-',dir='/private/tmp') as td:
        td = Path(td)
        inp, exe = td/'input.txt', td/'join'
        with inp.open('w') as f:
            for row in TIPS + RINGS:
                print(*row,file=f)
            for m in moves:
                print(*m,file=f)
            print(len(shell.index),file=f)
            print(*shell.index.keys(),file=f)
            print(len(targets)+len(controls),file=f)
            for ident,state,_,_ in targets+controls:
                print(ident,state.hex(),file=f)
            print(len(prefixes),file=f)
            for word,state in prefixes:
                print(''.join(format(m,'x') for m in word) or '-',state.hex(),file=f)
        subprocess.run(['c++','-std=c++17','-O3',str(HERE/'target_owned_heads.cpp'),
                        '-o',str(exe)],check=True)
        with inp.open('rb') as f:
            run = subprocess.run([str(exe)],stdin=f,capture_output=True,text=False,check=True)
        heads = {}
        for line in run.stdout.decode().splitlines():
            ident,word = line.split()
            assert ident not in heads
            heads[ident] = tuple(int(x,16) for x in word)
    assert all(i in heads for i,_,_,_ in controls), 'planted control missed'
    counts = Counter()
    strata = {}
    with args.witnesses.open('w') as f:
        for ident,state,stab,depth in targets+controls:
            control = ident.startswith('control-')
            head = heads.get(ident)
            if head is None:
                continue
            assert len(head) <= 8
            tail = shell.match(play(solved,head),state,11)
            assert tail is not None and len(tail) <= 11
            word = head+tail
            assert len(word) <= 19 and play(solved,word) == state
            if control:
                counts['planted_replayed'] += 1
            else:
                counts['verified'] += 1
                counts['cost_'+str(len(word))] += 1
                strata.setdefault((stab,depth),Counter())['verified'] += 1
                f.write(ident+'\t'+''.join(format(x,'x') for x in word)+'\n')
    counts['targets'] = len(targets)
    print(json.dumps({'input_sha256':sha256(args.targets.read_bytes()).hexdigest(),
        'raw_heads':4681*4096,'tail_limit':11,'total_limit':19,
        'counts':dict(counts),
        'verified_by_stratum':{f'{a}/{b}':dict(v) for (a,b),v in sorted(strata.items())},
        'seconds':round(time.monotonic()-start,3),
        'scope':'literal frame A<=4/B/B/A/B/A<=11; all raw heads, native join and replay; '
                'no symmetry transport, no unrestricted distance exclusion',
        'native_join_log':run.stderr.decode().strip()},indent=2))


if __name__ == '__main__':
    main()
