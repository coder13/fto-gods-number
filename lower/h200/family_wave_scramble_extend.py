"""Measure positive-only one/two-turn extensions of a frozen witness bank."""
import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import product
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
    p.add_argument("output", type=Path)
    p.add_argument("--region", type=Path)
    a = p.parse_args()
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
    can = Canonical()

    @lru_cache(maxsize=8192)
    def edge_frame(edge):
        probe = bytes(24) + edge + bytes(24)
        values = [bytes(get(probe)).translate(c) for get, c in can.edge]
        best = min(values)
        ids = [i for i, v in enumerate(values) if v == best]
        return ids[0] if len(ids) == 1 else None

    def canonical(x):
        g = edge_frame(x[24:36])
        return can.apply(x, g) if g is not None else can.key(x)[0]

    sources = []
    original = set()
    for x, w in sorted(rows.items()):
        x = bytes.fromhex(x)
        check(x, decode(w))
        original.add(canonical(x))
        sources.append((x, w))
    indexed = {bytes.fromhex(l) for l in unpack(a.snapshot / "local-indexed.tsv.gz").decode().splitlines()}
    bundle_raw = (a.snapshot / "local-bundle-manifest.json").read_bytes()
    require(sha(bundle_raw) == json.loads((a.snapshot / "local-snapshot.json").read_text())["bundle_sha256"],
            "bundle digest")
    bundle = {can.key(bytes(24) + bytes.fromhex(v["body"]))[0][24:]
              for v in json.loads(bundle_raw).values()}
    global_keys = set(json.loads(unpack(a.snapshot / "global-universe.json.gz"))["universe"])
    acts = [(itemgetter(*p), c + bytes(196)) for p, c in group_actions()]
    region = set()
    if a.region:
        data = (a.region / "bodies.tsv").read_bytes()
        require(sha(data) == json.loads((a.region / "manifest.json").read_text())["sha256"]["bodies.tsv"],
                "region digest")
        region = {bytes.fromhex(l.split()[1]) for l in data.decode().splitlines()}
    seen = set(original)
    exported = []
    reports = {}
    for depth in (1, 2):
        t = perf_counter()
        fresh = {}
        attempted = 0
        for x, w in sources:
            if len(decode(w)) + depth > 23:
                continue
            for extension in product(range(16), repeat=depth):
                y = play(x, extension)
                attempted += 1
                key = canonical(y)
                if key not in seen and key not in fresh:
                    fresh[key] = (y, x, w, extension)
        generation = perf_counter() - t
        t = perf_counter()
        hits = Counter()
        bodies = Counter()
        for key, (y, x, w, extension) in sorted(fresh.items()):
            sol = tuple(undo(extension)) + decode(w)
            require(check(y, sol) == check(x, decode(w)), "dual replay")
            require(canonical(y) == key, "canonical")
            hits["indexed"] += key in indexed
            hits["complete_body"] += key[24:] in bundle
            hits["global_universe"] += sha(min(bytes(get(key)).translate(c) for get, c in acts)) in global_keys
            if a.region:
                hits["region_body"] += key[24:] in region
            bodies[key[24:]] += 1
            exported.append("\t".join((key.hex(), y.hex(), "".join(format(m, "x") for m in sol),
                x.hex(), w, "".join(format(m, "x") for m in extension))))
        reports[str(depth)] = dict(attempted=attempted, new=len(fresh), bodies=len(bodies),
            max_per_body=max(bodies.values(), default=0), frozen_hits=dict(hits),
            generation_seconds=generation, verification_seconds=perf_counter()-t)
        seen.update(fresh)
    write_rows(a.output / "witnesses.tsv.gz", exported)
    result = dict(sources=len(sources), initial_canonical=len(original), depths=reports,
        region_body_count=len(region),
        witnesses_sha256=sha(unpack(a.output / "witnesses.tsv.gz")),
        wall_seconds=perf_counter()-start,
        scope="Positive-only extensions of original sources; depths are not recursively expanded. "
              "Frozen inventory overlap is reported per category, not a global proof.")
    (a.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
