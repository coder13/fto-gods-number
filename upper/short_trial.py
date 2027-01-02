"""Reconcile short-only hits and misses against one.txt and the flexible run.

Run in the folder containing one.txt, one29.tsv, sole{29,30,31}.{tsv,log}.
Only the flexible words enter the Lean catalogue. The separate trial measures
a restricted policy at the same fixed representative of each orbit.
"""
from collections import Counter
from hashlib import sha256
from itertools import zip_longest
from multiprocessing import Pool
from pathlib import Path

from convert import record


def check(args):
    budget, rows = args
    lengths = Counter()
    for line in rows:
        _, moves, _ = record(line)
        assert len(moves) <= budget
        lengths[len(moves)] += 1
    return lengths


def main():
    weights = {}
    for line in Path("one.txt").read_text().splitlines():
        raw, weight = line.split()
        assert raw not in weights and 48 % int(weight) == 0
        weights[raw] = int(weight)
    assert len(weights) == 651488 and sum(weights.values()) == 31242240
    previous = set(weights)
    example = None
    with Pool(4) as pool:
        for k in (29, 30, 31):
            miss = set()
            pairs = Counter()
            with open(f"sole{k}.log") as f:
                for line in f:
                    if line.startswith("uncovered "):
                        _, a, b, raw = line.split()
                        assert raw in weights and raw not in miss
                        assert min(int(a), int(b)) == 10 and max(int(a), int(b)) <= 11
                        miss.add(raw)
                        pairs[tuple(sorted((int(a), int(b))))] += 1
            assert miss <= previous
            hits = Path(f"sole{k}.tsv").read_bytes()
            lines = hits.decode("ascii").splitlines()
            assert [line.split("\t")[0] for line in lines] == [x for x in weights if x not in miss]
            lengths = Counter()
            for part in pool.imap(check, ((k, lines[i:i+4096]) for i in range(0,len(lines),4096))):
                lengths.update(part)
            print("budget", k, "solved", len(lines), "missing", len(miss), "by ranks", sorted(pairs.items()),
                  "lengths", sorted(lengths.items()), "sha256", sha256(hits).hexdigest(), flush=True)
            previous = miss
    with open("one29.tsv") as f:
        for raw, line in zip_longest(weights, f):
            assert line.split("\t")[0] == raw
            if example is None and raw in previous:
                _, w, _ = record(line)
                assert len(w) <= 29
                example = line.strip()
    assert example
    print("missed at 31 by short-only, solved by flexible", example)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    main()
