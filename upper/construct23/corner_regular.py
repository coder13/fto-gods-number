"""Build/check a small certificate for the physical corner permutation group."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import identity, solved, moves, play  # noqa: E402

I = bytes(range(24))
RECORD = struct.Struct("<HB")
CERT = Path(__file__).with_name("corner-regular.parents")
BANK = Path(__file__).with_name("universal-corners") / "closed.tsv"


def compose(a, b):
    return bytes(a[i] for i in b)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def build():
    generators = [m[:24] for m in moves[:8]]
    perms, index, parents = [I], {I: 0}, [(65535, 255)]
    for j, p in enumerate(perms):
        for m, g in enumerate(generators):
            q = compose(p, g)
            if q not in index:
                require(len(perms) < 65535, "certificate index overflow")
                index[q] = len(perms)
                perms.append(q)
                parents.append((j, m))
    return b"".join(RECORD.pack(*r) for r in parents)


def verify(data):
    require(len(data) % RECORD.size == 0, "truncated certificate")
    records = list(RECORD.iter_unpack(data))
    require(records and records[0] == (65535, 255), "root record")
    perms = [I]
    for j, (parent, move) in enumerate(records[1:], 1):
        require(parent < j and move < 8, "invalid parent")
        perms.append(compose(perms[parent], moves[move][:24]))
    group = set(perms)
    require(len(group) == len(perms) == 11520, "group size or duplicate")
    for p in perms:
        for m in moves:
            require(compose(p, m[:24]) in group, "not closed under a turn")
    colors = {bytes(solved[i] for i in p) for p in perms}
    require(len(colors) == len(group), "nontrivial solved-corner stabilizer")
    return group


def bank_union(group):
    raw = BANK.read_bytes()
    bank = []
    for line in raw.decode().splitlines():
        key, word = line.split("\t")
        p = bytes.fromhex(key)
        w = [int(c, 16) for c in word]
        require(p in group and play(identity, w) == p + identity[24:],
                "invalid body-fixing bank word")
        bank.append((p, len(w)))
    require(len({p for p, _ in bank}) == len(bank), "duplicate bank action")
    trits = []
    for t in range(81):
        w = []
        for j, f in enumerate((3, 4, 6, 7)):
            d = t // 3**j % 3
            if d:
                w.append(f if d == 1 else f ^ 8)
        trits.append((play(identity, w), len(w)))
    require(len({p[24:36] for p, _ in trits}) == 81, "edge collision")
    orders = [set(), set()]
    best = {}
    for b, nb in bank:
        for t, (p, nt) in enumerate(trits):
            cost = nb + nt
            if cost > 23:
                continue
            for order, q in enumerate((compose(b, p[:24]), compose(p[:24], b))):
                require(q in group, "corner product outside group")
                key = (t, q)
                orders[order].add(key)
                best[key] = min(cost, best.get(key, cost))
    return {
        "bank_words": len(bank), "trits": len(trits),
        "bank_then_trit": len(orders[0]), "trit_then_bank": len(orders[1]),
        "union": len(best), "reverse_only": len(orders[1] - orders[0]),
        "minimum_supplied_cost_histogram": dict(sorted(Counter(best.values()).items())),
        "bank_sha256": hashlib.sha256(raw).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.build:
        CERT.write_bytes(build())
    data = CERT.read_bytes()
    group = verify(data)
    result = {
        "certificate_sha256": hashlib.sha256(data).hexdigest(),
        "corner_site_group_order": len(group),
        "distinct_solved_corner_images": len(group),
        "scope": "physical corner actions; no full-puzzle symmetry novelty claimed",
        "bank": bank_union(group),
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
