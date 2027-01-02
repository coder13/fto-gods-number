"""Check the provenance and dual-model replay of a body-join export."""
import argparse
import json
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode
from family_wave_body_pilot_audit import sha, unpack
from model import play, require, undo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("closure", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--exclude", action="append", type=Path, default=[])
    a = p.parse_args()
    t = perf_counter()
    report = json.loads((a.output / "report.json").read_text())
    bank = {}
    for directory, file, field in ((a.snapshot, "verified.tsv.gz", "verified_sha256"),
                                  (a.closure, "added.tsv.gz", "added_sha256")):
        raw = unpack(directory / file)
        require(sha(raw) == json.loads((directory / "report.json").read_text())[field], "source digest")
        for line in raw.decode().splitlines():
            parts = line.split()
            x, w = parts[1:3] if field == "verified_sha256" else parts[:2]
            bank[x] = w
    sources = []
    for x, w in sorted(bank.items())[:report["sources"]]:
        state = bytes.fromhex(x)
        sources.append((state, check(state, decode(w)), tuple(undo(decode(w)))))
    known = {x for x, _, _ in sources}
    hashes = []
    for path in a.exclude:
        raw = unpack(path)
        hashes.append(sha(raw))
        for line in raw.decode().splitlines():
            _, x, w = line.split()
            state = bytes.fromhex(x)
            if state[24:] == sources[0][0][24:]:
                check(state, decode(w))
                known.add(state)
    require(hashes == report["excluded_sha256"], "exclusion digests")
    raw = unpack(a.output / "witnesses.tsv.gz")
    prov = unpack(a.output / "provenance.tsv.gz")
    require(sha(raw) == report["witness_sha256"] and sha(prov) == report["provenance_sha256"],
            "output digest")
    rows = {}
    for line in raw.decode().splitlines():
        key, x, w = line.split("\t")
        state = bytes.fromhex(x)
        require(sha(state) == key and key not in rows and state not in known, "new key")
        rows[key] = (state, decode(w))
    seen = set()
    for line in prov.decode().splitlines():
        key, pi, cut, left, right, si, split = line.split("\t")
        pi, cut, left, right, si, split = map(int, (pi, cut, left, right, si, split))
        require(key in rows and key not in seen and 0 <= pi < len(sources) and
                0 <= si < len(sources), "provenance key")
        _, goal, prefix = sources[pi]
        _, other_goal, suffix = sources[si]
        require(0 <= cut <= len(prefix) and 0 <= split <= len(suffix) and 0 <= left < 256 and
                0 <= right < 16 ** (report["bridge"] - 2), "cut range")
        l = divmod(left, 16)
        r = tuple((right >> (4*j)) & 15 for j in reversed(range(report["bridge"] - 2)))
        astate = play(goal, prefix[:cut] + l + r)
        bstate = play(other_goal, suffix[:split])
        require(astate[24:] == bstate[24:], "body alignment")
        forward = prefix[:cut] + l + r + suffix[split:]
        state, sol = rows[key]
        require(len(forward) <= 23 and play(goal, forward) == state and
                tuple(undo(forward)) == sol and check(state, sol) == goal, "dual replay")
        seen.add(key)
    require(seen == set(rows) and len(seen) == report["new"], "row count")
    print(json.dumps(dict(verified=len(seen), seconds=perf_counter()-t), indent=2))


if __name__ == "__main__":
    main()
