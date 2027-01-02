"""Check edge projection and inverse bounds against replayed legal scrambles."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import allow, frames, identity, moves, play, require, rotations, solved, step
from extend23 import check


def inv(p):
    return bytes(p.index(i) for i in range(len(p)))


def rank(e):
    r = used = 0
    for i, x in enumerate(e):
        require(0 <= x < 12 and not used & (1 << x), "edge rank")
        r = r * (12-i) + x - (used & ((1 << x)-1)).bit_count()
        used |= 1 << x
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("table", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output")
    table = a.table.read_bytes()
    require(sha256(table).hexdigest() ==
            "36472de196e7147d66532775f8f481d0cf3e1b29e6d4aac27984c3ff9237e23c", "table")
    def bound(s, inverse):
        e = bytes(x-24 for x in s[24:36])
        require(sorted(e) == list(range(12)), "edge permutation")
        pos = e if inverse else inv(e)
        return table[rank(pos[:10])]
    require(solved[24:36] == bytes(range(24,36)), "edge labels")
    def edge(p):
        return bytes(x-24 for x in p[24:36])
    h = {edge(p) for p in rotations}
    ms = {edge(p) for p in moves}
    ident = bytes(range(12))
    require(ident in h and all(inv(x) in h for x in h), "frame inverses")
    require(all(step(x,y) in h for x in h for y in h), "frame group")
    require(all(step(inv(x), step(m,x)) in ms for x in h for m in ms),
            "frame conjugation")
    for f in frames:
        require(bound(f, False) == bound(f, True) == 0, "goal")
    rng = Random(14920270105)
    for i in range(256):
        w = []
        for _ in range(1+i%24):
            w.append(rng.choice([m for m in range(16) if not w or allow[16*w[-1]+m]]))
        s = play(frames[i%len(frames)], w)
        check(s, [m ^ 8 for m in reversed(w)], limit=24)
        require(bound(s, False) <= len(w) and bound(s, True) <= len(w), "admissibility control")
    a.output.write_text(json.dumps(dict(controls=256, seed=14920270105,
        table_sha256=sha256(table).hexdigest(), frame_group_size=len(h),
        scope="Sampled dual-model replay and edge projection bounds; not a formal proof."),
        indent=2)+"\n")


if __name__ == "__main__":
    main()
