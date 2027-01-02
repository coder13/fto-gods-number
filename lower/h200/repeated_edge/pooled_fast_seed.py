"""Batch-check the canonical seed inventory before using it in a schedule.

Only selected canonical witnesses are retained. Both puzzle models verify
every retained witness, including the previously transferred seeds.
"""
import gzip
import json
import time
from pathlib import Path

from pooled_two_turn_closure import (ACTIONS, RENAMES, body_keys, corner_key,
    corner_tree, decode, digest, require)
from wave_neighbor_cover import bundles
from dual_replay import DualVerifier


def load_fast(schedule, seed_file):
    report = json.loads(schedule.read_text())
    seed = json.loads(seed_file.read_text())
    require(seed["report_sha256"] == digest(schedule.read_bytes()), "seed binding")
    rows = {b["source"]: b for b in report["bodies"]}
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    bodies, available, domains = {}, {}, {}
    assumed = set()
    for folder in bundles(report["stage"]):
        for label, rec in json.loads((folder / "manifest.json").read_text()).items():
            n = int(label)
            rawbody = bytes.fromhex(rec["body"])
            low, ties = body_keys(rawbody, ACTIONS)
            require(low.hex() == rows[n]["body"], "body binding")
            bodies[n] = low
            stabilizers = body_keys(low, ACTIONS)[1]
            available[n] = {}
            if len(stabilizers) == 1:
                domains[n] = set(range(len(corners)))
            else:
                domains[n] = {ci[corner_key(c, stabilizers, ACTIONS)[0]] for c in corners}

            # Cache the same corner transport for every word in this family.
            transport = {}
            def add(i, word):
                if i not in transport:
                    ck, _, g = corner_key(corners[i], ties, ACTIONS)
                    transport[i] = ci[ck], g
                k, g = transport[i]
                v = tuple(RENAMES[g][m] for m in word)
                require(len(v) <= 23, "word length")
                old = available[n].get(k)
                if old is None or (len(v), v) < (len(old), old):
                    available[n][k] = v

            parent = folder.parent
            if (parent / "selection.json").exists() and (parent / "transferred.tsv").exists():
                for line in (parent / "transferred.tsv").read_text().splitlines():
                    i, w = line.split()
                    add(int(i), decode(w))
                if (parent / "prefill.tsv").exists():
                    hashes = {digest(c + rawbody): i for i, c in enumerate(corners)}
                    for line in (parent / "prefill.tsv").read_text().splitlines():
                        h, w = line.split()
                        add(hashes[h], decode(w))
            else:
                assumed.add(n)
                raw = gzip.decompress((folder / f"{label}.txt.gz").read_bytes())
                require(digest(raw) == rec["ledger_sha256"], "source hash")
                lines = raw.decode().splitlines()
                require(lines[0] == "FTO1 " + rawbody.hex() and len(lines) == 11521,
                        "source format")
                for i, w in enumerate(lines[1:]):
                    add(i, decode(w))
    require(set(bodies) == set(rows) and assumed == set(seed["assumed_complete"]),
            "seed inventory")
    for proof in seed["proofs"]:
        n, k = proof["target"], proof["corner"]
        v = decode(proof["scramble"])
        require(k in domains[n] and k not in available[n] and len(v) <= 23, "seed proof")
        available[n][k] = v
    initial = sum(len(domains[n] - available[n].keys()) for n in bodies)
    require(initial == seed["remaining"], "seed count")
    with DualVerifier() as verifier:
        for n in sorted(bodies):
            require(available[n].keys() <= domains[n], "seed domain")
            for i, word in available[n].items():
                verifier.add(corners[i] + bodies[n], word)
        require(verifier.verify() == sum(map(len, available.values())), "dual seed count")
    return bodies, available, domains, initial


def compare(schedule, seed, reference_cache):
    from pooled_two_turn_closure import load_seed
    from pooled_seed_cache import load_or_build
    start = time.perf_counter()
    ref = load_or_build(reference_cache, schedule, seed, load_seed)
    loaded = time.perf_counter()
    fast = load_fast(schedule, seed)
    finished = time.perf_counter()
    require(fast == ref, "fast seed differs from reference")
    return dict(bodies=len(fast[0]), witnesses=sum(map(len, fast[1].values())),
                remaining=fast[3], reference_cache_seconds=round(loaded-start, 3),
                fast_build_seconds=round(finished-loaded, 3),
                scope="Full equality against the cached reference, with dual replay of all selected seeds.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    for name in ("schedule", "seed", "reference_cache"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    print(json.dumps(compare(a.schedule, a.seed, a.reference_cache), indent=2))
