"""Recover a charged A-tail from two physical states, using the Lean shell.

This is a positive-certificate producer. Failure is a native table lookup
failure, not a Lean proof of nonreachability. See PhysicalTailMatcher.lean.
"""
from itertools import product
import argparse
import json
import random
import re

from corner_prefix_supply import ROOT, HERE, SHIFT, B, solved, play, score


def sites(hexrow):
    return tuple(int(hexrow, 16).to_bytes(12, 'little'))


TIPS = (sites('130a07110e03170801150c05'),
        sites('100b04120f00140902160d06'),
        sites('3b3a393837363231302f2e2d'))
RINGS = (sites('221e1d201a18211f1c231b19'),
         sites('3435332b2c2a282927252624'))
assert sorted(sum((list(x) for x in TIPS + RINGS), [])) == list(range(60))


class Shell:
    def __init__(self):
        text = (ROOT / 'lean/Fto/ShellData.lean').read_text()
        pages = [int(x, 16) for x in re.findall(
            r'0x[0-9a-f]+', text.split('def page ',1)[1].split('def mask ',1)[0])]
        assert len(pages) == 720
        self.rows = [(pages[c//16] >> (1051*(c%16))) & ((1 << 1051)-1)
                     for c in range(11520)]
        self.index = {row & ((1 << 48)-1): c for c,row in enumerate(self.rows)}
        assert len(self.index) == 11520

    def hit(self, c, e, d):
        return d >= 11 or bool((self.rows[c] >> (160 + 81*d + e)) & 1)

    @staticmethod
    def shift(m, e):
        p = 3**(m%4)
        digit = e//p%3
        return e + (((digit+1+m//4)%3)-digit)*p

    def witness(self, c, e, d):
        assert self.hit(c,e,d)
        if c == 0 and e == 0:
            return ()
        assert d > 0
        for m in range(8):
            prev = (self.rows[c] >> (48+14*m)) & ((1 << 14)-1)
            assert prev < 11520
            pe = self.shift(m ^ 4,e)
            if self.hit(prev,pe,d-1):
                return (SHIFT[m],) + self.witness(prev,pe,d-1)
        raise AssertionError(('positive shell bit without predecessor',c,e,d))

    def match(self, source, target, budget):
        if budget < 0 or score(source) != score(target):
            return None
        pairs = {(source[TIPS[0][i]], source[TIPS[1][i]]): i for i in range(12)}
        assert len(pairs) == 12, 'source must have legal distinct tip pairs'
        try:
            p = tuple(pairs[(target[TIPS[0][i]], target[TIPS[1][i]])]
                      for i in range(12))
        except KeyError:
            return None
        if any(source[TIPS[2][p[i]]] != target[TIPS[2][i]] for i in range(12)):
            return None
        c = self.index.get(sum(x << (4*i) for i,x in enumerate(p)))
        if c is None:
            return None
        # Enumerate all trits compatible with the literal two ring copies.
        # Repeated colours may allow more than one offset.
        offsets = []
        for f in range(4):
            offsets.append([d for d in range(3) if all(
                source[ring[3*f+(i+d)%3]] == target[ring[3*f+i]]
                for ring in RINGS for i in range(3))])
        for digits in product(*offsets):
            e = sum(d*3**f for f,d in enumerate(digits))
            for d in range(min(budget,11)+1):
                if self.hit(c,e,d):
                    w = self.witness(c,e,d)
                    assert len(w) <= d and play(source,w) == target
                    return w
        return None


def controls():
    shell = Shell()
    rng = random.Random(20270102)
    table = (HERE / 'multi_segment_heads.tsv').read_text().splitlines()
    positive = negative = 0
    for line in rng.sample(table,32):
        _, word = line.split()
        source = play(solved,tuple(int(x,16) for x in word))
        tail = tuple(rng.choice(SHIFT) for _ in range(rng.randrange(12)))
        target = play(source,tail)
        got = shell.match(source,target,len(tail))
        assert got is not None and play(source,got) == target and len(got) <= len(tail)
        positive += 1
        # A differing conserved score rules out an A-only continuation.
        for m in B:
            other = play(source,(m,))
            if score(other) != score(source):
                assert shell.match(source,other,11) is None
                negative += 1
                break
    # Exhaustive small-radius controls include both reachable states and
    # off-schedule targets, independently enumerated as physical words.
    comparisons = 0
    for line in rng.sample(table,8):
        _, word = line.split()
        source = play(solved, tuple(int(x,16) for x in word))
        for d in range(3):
            reachable = {play(source,w) for n in range(d+1)
                         for w in product(SHIFT,repeat=n)}
            probes = reachable | {play(source,w) for w in product(B,repeat=2)}
            for target in probes:
                got = shell.match(source,target,d)
                assert (got is not None) == (target in reachable)
                if got is not None:
                    assert len(got) <= d and play(source,got) == target
                comparisons += 1
    print(json.dumps({'positive_replayed':positive, 'score_mismatch_controls':negative,
        'exhaustive_radius_0_2_comparisons':comparisons,
        'scope':'native positive certificate producer; no negative completeness claim'},indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', help='legal source state, 60 site bytes in hex')
    parser.add_argument('--target', help='target state, 60 site bytes in hex')
    parser.add_argument('--budget', type=int, default=11)
    args = parser.parse_args()
    if args.source is None and args.target is None:
        controls()
    else:
        if args.source is None or args.target is None or args.budget < 0:
            parser.error('provide both states and a nonnegative budget')
        try:
            source, target = bytes.fromhex(args.source), bytes.fromhex(args.target)
        except ValueError:
            parser.error('states must be hexadecimal')
        if len(source) != 60 or len(target) != 60:
            parser.error('states must each contain 60 bytes')
        word = Shell().match(source,target,args.budget)
        print(json.dumps({'word': None if word is None else ''.join(format(m,'x') for m in word),
            'cost': None if word is None else len(word),
            'status': 'no native match' if word is None else 'physical replay passed'}))

