"""Replay three Pi round-eight shortenings in two independent models."""
import hashlib
import json
import sys

from model import ROOT, identity, moves, require, step

sys.path.insert(0, str(ROOT / "upper"))
import convert
import stickers32

PAIRS = (
    ("1d76bed1376af65bf52adad5", "1d76bed1376af65bfa"),
    ("1d76bed1376af65bf59aaadb", "1d76bed1376af65bf59db"),
    ("1d76bed1376af65bf59a3ad8", "1d76bed1376af65bf5923d8"),
)


def replay():
    physical = {convert.move(name): p for name, p in stickers32.moves().items()}

    def permutation(scramble, start, generators):
        p = start
        for c in scramble:
            p = step(p, generators[int(c, 16)])
        return p

    rows = []
    for candidate, witness in PAIRS:
        require(len(candidate) == 24 and len(witness) <= 23, "length")
        p = permutation(candidate, identity, moves)
        q = permutation(witness, identity, moves)
        a = permutation(candidate, bytes(range(72)), physical)
        b = permutation(witness, bytes(range(72)), physical)
        require(p == q and a == b, "labelled replay")
        rows.append(dict(candidate=candidate, witness=witness, length=len(witness),
                         native_sha256=hashlib.sha256(p).hexdigest(),
                         geometric_sha256=hashlib.sha256(a).hexdigest()))
    return rows


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
