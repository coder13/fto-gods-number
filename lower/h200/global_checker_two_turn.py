"""Sufficient two-turn whole-body transfer screen on frozen complete ledgers.

For source x and path p, a solution w for x transfers to p(x) as
inverse(p) ++ w. Only commute actual commuting moves and combine turns of
one face. Failure of this procedure says nothing about true distance.
"""
import gzip
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "upper/construct23/body_pilot"
sys.path[:0] = [str(PILOT), str(PILOT.parent)]
from model import play, identity, moves, frames, corner_tree
from neighbor_seeds import COMMUTES, ACTIONS
from neighbor_transfer import body_image

def sha(data):
    return hashlib.sha256(data).hexdigest()

def prepend(m, w):
    """Equivalent scramble, using only same-face and commuting-face identities."""
    for j, x in enumerate(w):
        if m % 8 == x % 8:
            replacement = () if m != x else (m ^ 8,)
            return w[:j] + replacement + w[j+1:]
        if not COMMUTES[m][x]:
            break
    return (m,) + w

def transfer(path, w):
    for m in path:
        w = prepend(m ^ 8, w)
    return w

def sources():
    manifest_path = PILOT.parent / "residual23/local-bundle-manifest.json"
    manifest = json.loads(manifest_path.read_text())
    for row, rec in sorted(manifest.items(), key=lambda x: int(x[0])):
        raw = gzip.decompress((PILOT.parent / "families/bundle" / f"{row}.txt.gz").read_bytes())
        assert sha(raw) == rec["ledger_sha256"]
        lines = raw.decode().splitlines()
        body = bytes.fromhex(rec["body"])
        assert lines[0] == "FTO1 " + body.hex() and len(lines) == 11521
        yield row, body, [tuple(int(c, 16) for c in w) if w != "-" else () for w in lines[1:]]
    for p in [PILOT / "multi-parent-run"] + sorted((PILOT / "closure-six").glob("[0-5]")):
        body = bytes.fromhex(json.loads((p / "selection.json").read_text())["selected_body"])
        words = dict(line.split() for line in (p / "words.tsv").read_text().splitlines())
        assert set(map(int, words)) == set(range(11520))
        yield str(p.relative_to(PILOT)), body, [tuple(int(c, 16) for c in words[str(i)]) if words[str(i)] != "-" else () for i in range(11520)]

def main():
    start = time.monotonic()
    bank = list(sources())
    paths = [(a,b) for a in range(16) for b in range(16) if a % 8 != b % 8]
    stats = Counter()
    candidates = defaultdict(list)
    known = {min(body_image(b,p,c) for p,c in ACTIONS) for _,b,_ in bank}
    corners = sorted(corner_tree())
    assert len(corners) == 11520
    for row, body, words in bank:
        # Reject quickly on long solutions. The full bank is checked for survivors.
        ordered = sorted(range(len(words)), key=lambda i: (-len(words[i]), sha(f"two-turn-v1:{i}".encode())))
        for path in paths:
            for i in ordered:
                stats["row_tests"] += 1
                if len(transfer(path, words[i])) > 23:
                    break
            else:
                stats["successful_source_paths"] += 1
                target = play(bytes(24)+body, path)[24:]
                key = min(body_image(target,p,c) for p,c in ACTIONS)
                if key not in known:
                    candidates[key].append((row, path))
                # Recheck the actual transported solution on every corner.
                for corner, w in zip(corners, words, strict=True):
                    v = transfer(path, w)
                    assert len(v) <= 23
                    t = play(corner+body, path)
                    assert t[24:] == target and play(t, v) in frames
                    stats["replayed_rows"] += 1
    result = dict(sources=len(bank), paths_per_source=len(paths), **stats,
                  new_body_orbits=len(candidates),
                  candidates=[dict(body=k.hex(), sources=v) for k,v in sorted(candidates.items())],
                  seconds=round(time.monotonic()-start,3),
                  scope="Native sufficient transfer screen only; no new Lean or global coverage credit.")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
