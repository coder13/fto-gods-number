"""Join verified scrambles at equal intermediate bodies on one frozen body."""
import argparse
import gzip
import json
from collections import defaultdict
from operator import itemgetter
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode, write_rows
from family_wave_body_pilot_audit import sha, unpack
from global_checker_target_ownership import Canonical
from model import group_actions, moves, play, require, undo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("closure", type=Path)
    p.add_argument("multipath", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    raw = unpack(a.snapshot / "verified.tsv.gz")
    require(sha(raw) == json.loads((a.snapshot / "report.json").read_text())["verified_sha256"],
            "base digest")
    known = {x: w for _, x, w in (l.split() for l in raw.decode().splitlines())}
    for directory in (a.closure, a.multipath):
        raw = unpack(directory / "added.tsv.gz")
        require(sha(raw) == json.loads((directory / "report.json").read_text())["added_sha256"],
                "addition digest")
        for line in raw.decode().splitlines():
            x, w, *_ = line.split()
            require(x not in known, "duplicate source")
            known[x] = w
    rows = sorted(known.items())
    groups = defaultdict(list)
    paths = []
    for i, (x, w) in enumerate(rows):
        sol = decode(w)
        goal = check(bytes.fromhex(x), sol)
        path = tuple(undo(sol))
        states = [goal]
        for m in path:
            states.append(play(states[-1], (m,)))
        require(states[-1].hex() == x, "source replay")
        paths.append((path, states))
        for j, state in enumerate(states):
            groups[state[24:]].append((i, j, state))
    generation = perf_counter() - start
    found = {}
    candidates = 0
    for group in groups.values():
        for i, j, state in group:
            path, _ = paths[i]
            if j == len(path):
                continue
            suffix = path[j:]
            perm = bytes(range(60))
            for m in suffix:
                perm = bytes(perm[k] for k in moves[m])
            apply = itemgetter(*perm)
            for k, h, other in group:
                if other[:24] == state[:24] or h + len(suffix) > 23:
                    continue
                candidates += 1
                x = bytes(apply(other)).hex()
                if x in known:
                    continue
                joined = paths[k][0][:h] + suffix
                w = "".join(format(m, "x") for m in undo(joined))
                proof = (w, i, j, k, h)
                previous = found.get(x)
                if previous is None or (len(w), w) < (len(previous[0]), previous[0]):
                    found[x] = proof
    join_seconds = perf_counter() - start - generation
    verify_start = perf_counter()
    exported = []
    for x, (w, i, j, k, h) in sorted(found.items()):
        path, states = paths[i]
        other_path, other_states = paths[k]
        require(states[j][24:] == other_states[h][24:] and
                states[j][:24] != other_states[h][:24], "join alignment")
        joined = other_path[:h] + path[j:]
        require(tuple(undo(decode(w))) == joined, "join provenance")
        goal = check(bytes.fromhex(x), decode(w))
        require(goal == other_states[0] and play(goal, joined).hex() == x, "dual replay")
        exported.append("\t".join((x, w or "-", *rows[i], str(j), *rows[k], str(h))))
    verify_seconds = perf_counter() - verify_start
    write_rows(a.output / "added.tsv.gz", exported)
    t = perf_counter()
    can = Canonical()
    indexed = {bytes.fromhex(l) for l in unpack(a.snapshot / "local-indexed.tsv.gz").decode().splitlines()}
    bundle_raw = (a.snapshot / "local-bundle-manifest.json").read_bytes()
    require(sha(bundle_raw) == json.loads((a.snapshot / "local-snapshot.json").read_text())["bundle_sha256"],
            "bundle digest")
    bundle = {can.key(bytes(24) + bytes.fromhex(v["body"]))[0][24:]
              for v in json.loads(bundle_raw).values()}
    global_keys = set(json.loads(unpack(a.snapshot / "global-universe.json.gz"))["universe"])
    acts = [(itemgetter(*p), c + bytes(196)) for p, c in group_actions()]
    hits = [0, 0, 0, 0]
    for x in found:
        state = bytes.fromhex(x)
        key, _ = can.key(state)
        flags = (key in indexed, key[24:] in bundle,
                 sha(min(bytes(get(state)).translate(c) for get, c in acts)) in global_keys)
        for i, flag in enumerate((*flags, any(flags))):
            hits[i] += flag
    result = dict(initial=len(known), groups=len(groups), eligible_pairs=candidates,
        added=len(found), covered=len(known)+len(found), frozen_overlap=hits,
        fresh_against_frozen=len(found)-hits[-1], generation_seconds=generation,
        join_seconds=join_seconds, replay_seconds=verify_seconds,
        overlap_seconds=perf_counter()-t, total_wall_seconds=perf_counter()-start,
        added_sha256=sha(unpack(a.output / "added.tsv.gz")),
        scope="One body, positive-only; no global credit. Rows contain target, solution, "
              "suffix-source state/solution, join index, prefix-source state/solution, join index.")
    (a.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
