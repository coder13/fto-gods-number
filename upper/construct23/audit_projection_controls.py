"""Small controls for the legacy reverse projection. No BFS or census."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "lower/h200"))
from model import solved, frames, play, step, group_actions, moves, identity
from global_checker_rectangle_membership import btrits, sites

base = root / "lower/h200/results/global-ordinary184"
zone = bytes(range(24, 36)) + bytes(sites)

def project(s):
    return bytes(s[i] for i in zone)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

targets = {int(p[0]): bytes.fromhex(p[2])
           for line in (base / "ordinary.tsv").read_text().splitlines()
           if (p := line.split())}
positive = []
for line in (base / "reverse.tsv").read_text().splitlines():
    draw, frame, opening, first, middle, last = line.split()
    word = ([] if opening == "-" else [int(c, 16) for c in opening])
    word += btrits(int(first)) + [int(c, 16) for c in middle] + btrits(int(last))
    got = project(play(frames[int(frame)], word))
    assert got == targets[int(draw)]
    positive.append({"draw": int(draw), "frame": int(frame), "word": "".join(format(m,"x") for m in word),
                     "projected": got.hex()})

# This is the fixed negative control from reverse.md. Check its swap symmetry
# here. The exhaustive negative projection check remains in the pinned
# legacy producer and is deliberately not repeated by this light audit.
edge = bytes(24 + int(c,16) for c in "63142750a89b")
example = solved[:24] + edge + solved[36:]
def apply(s, p, c):
    return bytes(c[s[p[i]]] for i in range(60))
swap = [(p,c) for p,c in group_actions()
        if p[36] in set(sites) and apply(solved,p,c)==solved
        and all(p[p[i]] == i for i in range(60))
        and bytes(p[i]-24 for i in range(24,36)) == bytes.fromhex("040506070001020308090a0b")]
assert swap
assert any(apply(example,p,c)==example for p,c in swap)
print(json.dumps({"positive_projected_controls": positive,
    "negative_control": {"edge": "63142750a89b", "centres": "solved",
      "swap_fixed": True, "scope": "legacy exhaustive negative in reverse.md; not rerun"},
    "sources": {n:digest(base/n) for n in ("ordinary.tsv","reverse.tsv","reverse.md")},
    "producer_sha256":digest(root/"lower/h200/global_checker_reverse039.py")}, indent=2))
