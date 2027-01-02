"""Test cyclic shifts and inversion of verified scrambles on a frozen panel."""
import argparse
import gzip
import json
from collections import Counter
from operator import itemgetter
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode, write_rows
from family_wave_body_pilot_audit import sha, unpack
from global_checker_target_ownership import Canonical
from model import group_actions, play, require, undo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("closure", type=Path)
    p.add_argument("region", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--sources", type=int, default=256)
    a = p.parse_args()
    require(1 <= a.sources <= 2261, "source bound")
    a.output.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    raw = unpack(a.snapshot / "verified.tsv.gz")
    require(sha(raw) == json.loads((a.snapshot / "report.json").read_text())["verified_sha256"],
            "snapshot digest")
    rows = {x: w for _, x, w in (l.split() for l in raw.decode().splitlines())}
    raw = unpack(a.closure / "added.tsv.gz")
    require(sha(raw) == json.loads((a.closure / "report.json").read_text())["added_sha256"],
            "closure digest")
    rows.update((x, w) for x, w, *_ in (l.split() for l in raw.decode().splitlines()))
    region_raw = (a.region / "bodies.tsv").read_bytes()
    require(sha(region_raw) == json.loads((a.region / "manifest.json").read_text())["sha256"]["bodies.tsv"],
            "region digest")
    bodies = {bytes.fromhex(l.split()[1]) for l in region_raw.decode().splitlines()}
    can = Canonical()
    indexed = {bytes.fromhex(l) for l in unpack(a.snapshot / "local-indexed.tsv.gz").decode().splitlines()}
    global_keys = set(json.loads(unpack(a.snapshot / "global-universe.json.gz"))["universe"])
    acts = [(itemgetter(*p), c + bytes(196)) for p, c in group_actions()]
    seen = set()
    counts = {}
    exported = []
    source_rows = sorted(rows.items())[:a.sources]
    sources = []
    for x, w in source_rows:
        sol = decode(w)
        goal = check(bytes.fromhex(x), sol)
        sources.append((x, w, goal, tuple(undo(sol))))
    for mode in ("original", "inverse", "rotation", "inverse_rotation"):
        local = set()
        attempted = 0
        for source, sw, goal, path in sources:
            base = tuple(undo(path)) if "inverse" in mode else path
            offsets = range(1, len(base)) if "rotation" in mode else (0,)
            for offset in offsets:
                pth = base[offset:] + base[:offset]
                x = play(goal, pth)
                attempted += 1
                key, _ = can.key(x)
                if key in local:
                    continue
                local.add(key)
                if key in seen:
                    continue
                w = "".join(format(m, "x") for m in undo(pth))
                require(check(x, decode(w)) == goal, "dual replay")
                exported.append("\t".join((key.hex(), x.hex(), w, source, sw, mode, str(offset))))
        new = local - seen
        hits = Counter()
        for key in new:
            hits["region_body"] += key[24:] in bodies
            hits["indexed"] += key in indexed
            hits["global_universe"] += sha(min(bytes(get(key)).translate(c) for get, c in acts)) in global_keys
        counts[mode] = dict(attempted=attempted, canonical=len(local), incremental=len(new),
                            frozen_hits=dict(hits))
        seen.update(local)
    write_rows(a.output / "witnesses.tsv.gz", exported)
    result = dict(sources=len(sources), modes=counts, canonical_total=len(seen),
        witnesses_sha256=sha(unpack(a.output / "witnesses.tsv.gz")),
        wall_seconds=perf_counter()-start,
        scope="Canonical unique states from cyclic shifts and inverse scrambles. "
              "Region hits count bodies only; no global proof credit or exhaustive coverage.")
    (a.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
