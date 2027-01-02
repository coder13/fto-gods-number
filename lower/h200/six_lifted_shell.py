"""Lifted left frontier census, separate from six_multi positive evidence.

Run python3 -B lower/h200/six_lifted_shell.py for cheap algebra and a
normal-word upper bound. Add --depth 8 to count and replay every lifted
row on one native ARM64 thread. Scratch files go in a temporary directory.
The count does not exclude a solution to any target.
"""
import argparse
from itertools import product
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from inverse_six_test import conjugate
from model import identity, moves, play, require, rotations, solved, step
from six_lifts import G, K, images
from six_mixed import action, inv
from six_mixed_witnesses import BANK, unpack
from twist_ball import key
from twist_packed import model

AXES = ((0, 7), (1, 6), (2, 3), (4, 5))


def bound():
    # Reduced blocks are a single signed face or both opposite faces.
    # Sorting a block after conjugation can change the written order only.
    counts = [0]*9
    for p, _ in K:
        turn = conjugate(p)
        singles, pairs = [], []
        for a, b in AXES:
            singles.append(sum(turn[j] == j for j in (a, b, a+8, b+8)))
            pairs.append(sum({turn[i], turn[j]} == {i, j}
                             for i, j in product((a, a+8), (b, b+8))))
        dp = [[0]*4]
        for d in range(1, 9):
            def prior(n, j):
                return 0 if n < 0 else 1 if n == 0 else sum(dp[n])-dp[n][j]
            dp.append([singles[j]*prior(d-1, j) + pairs[j]*prior(d-2, j) for j in range(4)])
            counts[d] += sum(dp[d])
    require(len(K) == 48 and all(c % 48 == 0 for c in counts), 'Burnside')
    return [1]+[c//48 for c in counts[1:]]


def orientation(p):
    require(all(len({p[j+k]//4 for k in range(4)}) == 1 for j in range(0, 24, 4)), 'block')
    d, = {(p[j+1]-p[j]) % 4 for j in range(24) if j % 4 != 3}
    require(d in (1, 3), 'orientation')
    return d


def validate():
    require(all(orientation(p) == 1 for p in moves+rotations), 'move shape')
    require(len(set(solved[24:36])) == 12, 'ambiguous edge')
    require(len({tuple(solved[j+(k+u)%4] for k in range(4))
                 for j in range(0, 24, 4) for u in range(4)}) == 24, 'ambiguous corner')
    require(all((r, identity) in G for r in rotations), 'pure rotations')
    # Check the lifted group operation directly on all 576² pairs.
    table = {(p, c): action(p, c) for p, c in G}
    require(len(set((p, a) for (p, _), a in table.items())) == 576, 'lifted action size')
    for (p, c), a in table.items():
        for (q, b), u in table.items():
            require(table[q.translate(p+bytes(196)), c.translate(b+bytes(196))] ==
                    a.translate(u+bytes(196)), 'composition')
    for p, c in G:
        a = action(p, c)
        require(orientation(p) == orientation(a), 'corner handedness')
        require((inv(a), c) in G, 'target transporter')
        require(all(step(a, step(r, p)) in rotations for r in rotations), 'frame closure')
        require(all(step(moves[j], p) == step(p, moves[k])
                    for j, k in enumerate(conjugate(p))), 'move transport')
    require(all(action(p, c) == inv(p) for p, c in K), 'conjugation')
    require(len({step(moves[i], moves[j]) for a, b in AXES for i, j in
                 product((a, a+8), (b, b+8)) if step(moves[i], moves[j]) ==
                 step(moves[j], moves[i])}) == 16, 'opposite commutation')


def example():
    # The first colored collision found in the lifted frontier at six turns.
    v, u = (play(*unpack(token, 6)) for token in (72295267, 71561782))
    require(v != u and step(solved, v) == step(solved, u), 'not a colored collision')
    h, = (s.split()[1] for s in (BANK/'words.tsv').read_text().splitlines()
          if s.split()[0] == '10614')
    variants = images(bytes.fromhex(h))
    a, b = ({key(step(t, w)) for t in variants} for w in (v, u))
    require((len(a), len(b), len(a & b)) == (8, 8, 2), 'unexpected target images')
    print('10614 after two lifts of one colored row: 8 images each, 2 common', flush=True)


def run(depth):
    with TemporaryDirectory() as name:
        tmp = Path(name)
        exe = tmp/'lifts'
        subprocess.run(['c++', '-std=c++17', '-O3', '-march=native', '-pthread',
                        Path(__file__).with_suffix('.cpp'), '-o', exe], check=True)
        model(tmp)
        with (tmp/'model').open('ab') as f:
            f.write(b''.join(rotations))
            f.write(b''.join(action(p, c) for p, c in G))
        subprocess.run([exe, str(depth)], cwd=tmp, check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth', type=int, choices=range(1, 9))
    args = parser.parse_args()
    validate()
    example()
    require(bound() == [1, 1, 6, 56, 726, 9360, 121016, 1564416, 20225128], 'word bound')
    print('normal-word bound', bound(), flush=True)
    if args.depth:
        run(args.depth)
