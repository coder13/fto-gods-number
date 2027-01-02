"""Target-directed two-turn transfer from the frozen pooled closure.

The seed policy matches global_checker_pooled_closure. New witnesses are
available only in the following round. This is a conditional schedule.
"""
import argparse
import gzip
import json
import sys
import time
from collections import defaultdict
from operator import itemgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "lower/h200"),
                str(ROOT / "upper/construct23/body_pilot"), str(ROOT / "upper/construct23"),
                str(ROOT / "upper/construct23/residual23")]
from global_checker_pooled_schedule import digest
from global_checker_body_union import body_keys, corner_key
from global_checker_pooled_closure import decode, encode
from model import corner_tree, frames, group_actions, play, require, identity, moves, step
from extend23 import rename
from wave_neighbor_cover import bundles
from commuting_finish import reduce_prefix
from neighbor_transfer import ball
from dual_replay import DualVerifier
from pooled_body_index import BodyIndex
from pooled_seed_cache import load_or_build

ACTIONS = [(p, c + bytes(196)) for p, c in group_actions()]
RENAMES = [tuple(rename(p, range(16))) for p, _ in group_actions()]


def shorten(route, word, paths, prefix_limit):
    """Return the shortest verified local rewrite or commuting reduction."""
    best = reduce_prefix(route, word)
    if paths is None:
        return best
    state = play(identity, route)
    for k in range(min(prefix_limit, len(word)) + 1):
        v = paths.get(state)
        if v is not None:
            candidate = v + word[k:]
            if (len(candidate), candidate) < (len(best), best):
                best = candidate
        if k < min(prefix_limit, len(word)):
            state = step(state, moves[word[k]])
    return best


def matching_routes(body, index, depth):
    # The edge projection is a necessary condition for a body match.
    # Preserve every path and transporter, including paths with equal edges.
    edge_keys = {raw[:12] for raw in index.entries}
    getters = [itemgetter(*(j - 24 for j in m[24:36])) for m in moves]
    def walk(edge, route, remaining):
        if remaining == 0:
            if edge in edge_keys:
                raw = play(bytes(24) + body, route)[24:]
                for source, g in index.find(raw):
                    yield source, route, g
            return
        for m, gather in enumerate(getters):
            if not route or route[-1] % 8 != m % 8:
                yield from walk(bytes(gather(edge)), route + (m,), remaining - 1)
    for length in range(2, depth + 1):
        yield from walk(body[:12], (), length)


def load_seed(schedule, seed_file):
    report = json.loads(schedule.read_text())
    seed = json.loads(seed_file.read_text())
    require(seed["report_sha256"] == digest(schedule.read_bytes()), "seed binding")
    rows = {b["source"]: b for b in report["bodies"]}
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    bodies = {}
    stabilizers = {}
    available = {}
    domains = {}
    assumed = set()
    for folder in bundles(report["stage"]):
        for label, rec in json.loads((folder / "manifest.json").read_text()).items():
            n = int(label)
            rawbody = bytes.fromhex(rec["body"])
            low, ties = body_keys(rawbody, ACTIONS)
            require(low.hex() == rows[n]["body"], "body binding")
            bodies[n] = low
            stabilizers[n] = body_keys(low, ACTIONS)[1]
            available[n] = {}
            domains[n] = {ci[corner_key(c, stabilizers[n], ACTIONS)[0]] for c in corners}
            def add(i, w):
                ck, _, g = corner_key(corners[i], ties, ACTIONS)
                v = tuple(RENAMES[g][m] for m in w)
                require(len(v) <= 23 and play(ck + low, v) in frames, "seed replay")
                k = ci[ck]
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
                require(lines[0] == "FTO1 " + rawbody.hex() and len(lines) == 11521, "source format")
                for i, w in enumerate(lines[1:]):
                    add(i, decode(w))
    require(set(bodies) == set(rows) and assumed == set(seed["assumed_complete"]), "seed inventory")
    for proof in seed["proofs"]:
        n, k = proof["target"], proof["corner"]
        v = decode(proof["scramble"])
        require(k in domains[n] and k not in available[n] and len(v) <= 23
                and play(corners[k] + bodies[n], v) in frames, "seed proof replay")
        available[n][k] = v
    initial = sum(len(domains[n] - available[n].keys()) for n in bodies)
    require(initial == seed["remaining"], "seed count")

    return bodies, available, domains, initial


def seed_builder(fast):
    if fast:
        from pooled_fast_seed import load_fast
        return load_fast
    return load_seed


def run(schedule, seed_file, output, depth=2, cache=None, rewrite=0, fast=False):
    start = time.perf_counter()
    bodies, available, domains, initial = load_or_build(cache, schedule, seed_file, seed_builder(fast))
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    # Build only routes between represented body orbits, from each missing target.
    index = BodyIndex(bodies, ACTIONS)
    incoming = defaultdict(list)
    for dest in bodies:
        if not domains[dest] - available[dest].keys():
            continue
        incoming[dest].extend(matching_routes(bodies[dest], index, depth))
    paths = ball(4) if rewrite else None
    setup = time.perf_counter() - start
    proofs = []
    rounds = []
    with DualVerifier() as verifier:
        while True:
            offers = {}
            for dest, routes in incoming.items():
                for k in sorted(domains[dest] - available[dest].keys()):
                    s = corners[k] + bodies[dest]
                    for source, q, g in routes:
                        moved = play(s, q)
                        p, c = ACTIONS[g]
                        z = bytes(moved[j] for j in p).translate(c)
                        i = ci[z[:24]]
                        w = available[source].get(i)
                        if w is None:
                            continue
                        inv = [0] * 16
                        for m, x in enumerate(RENAMES[g]):
                            inv[x] = m
                        v = tuple(inv[m] for m in w)
                        sol = shorten(q, v, paths, rewrite)
                        if len(sol) > 23:
                            continue
                        require(play(s, sol) in frames, "transfer replay")
                        old = offers.get((dest, k))
                        if old is None or (len(sol), sol) < (len(old[0]), old[0]):
                            offers[dest, k] = (sol, source, i, q, g)
            if not offers:
                break
            rounds.append(len(offers))
            for (dest, k), (sol, source, i, q, g) in sorted(offers.items()):
                verifier.add(corners[k] + bodies[dest], sol)
                proofs.append(dict(round=len(rounds), target=dest, corner=k, source=source,
                    source_corner=i, route=q, action=g, scramble=encode(sol)))
            for (dest, k), (sol, *_) in offers.items():
                available[dest][k] = sol
        count = verifier.verify()
    result = dict(depth=depth, rewrite=rewrite, fast_seed=fast, schedule_sha256=digest(schedule.read_bytes()),
        seed_sha256=digest(seed_file.read_bytes()), initial_missing=initial,
        rounds=rounds, added=count, remaining=initial-count, proofs=proofs,
        setup_seconds=round(setup, 3), seconds=round(time.perf_counter()-start, 3),
        scope="Conditional bounded transfers after the frozen one-turn closure. "
              "Assumes the same complete seed families. No global novelty claim.")
    with output.open("x") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print({k: v for k, v in result.items() if k != "proofs"})


def audit(schedule, seed_file, evidence, cache=None):
    report = json.loads(evidence.read_text())
    require(report["schedule_sha256"] == digest(schedule.read_bytes()) and
            report["seed_sha256"] == digest(seed_file.read_bytes()), "input binding")
    bodies, available, domains, initial = load_or_build(cache, schedule, seed_file, seed_builder(report.get("fast_seed", False)))
    corners = sorted(corner_tree())
    rewrite = report.get("rewrite", 0)
    require(0 <= rewrite <= 6, "rewrite limit")
    paths = ball(4) if rewrite else None
    from itertools import groupby
    count = 0
    rounds = []
    with DualVerifier() as verifier:
        for number, group in groupby(report["proofs"], key=lambda p: p["round"]):
            require(number == len(rounds) + 1, "round order")
            pending = {}
            for proof in group:
                d, k = proof["target"], proof["corner"]
                source, i = proof["source"], proof["source_corner"]
                q, g = tuple(proof["route"]), proof["action"]
                require(2 <= len(q) <= report.get("depth", 2) <= 5 and all(0 <= m < 16 for m in q)
                        and all(a % 8 != b % 8 for a, b in zip(q, q[1:])), "route")
                require(k in domains[d] and k not in available[d] and
                        (d, k) not in pending and i in available[source], "dependency")
                target = corners[k] + bodies[d]
                moved = play(target, q)
                p, c = ACTIONS[g]
                aligned = bytes(moved[j] for j in p).translate(c)
                require(aligned == corners[i] + bodies[source], "alignment")
                inverse = [0] * 16
                for m, x in enumerate(RENAMES[g]):
                    inverse[x] = m
                word = tuple(inverse[m] for m in available[source][i])
                sol = shorten(q, word, paths, rewrite)
                require(len(sol) <= 23 and encode(sol) == proof["scramble"]
                        and play(target, sol) in frames, "transfer replay")
                verifier.add(target, sol)
                pending[d, k] = sol
                count += 1
            rounds.append(len(pending))
            for (d, k), sol in pending.items():
                available[d][k] = sol
        require(verifier.verify() == count, "dual count")
    require(initial == report["initial_missing"] and count == report["added"]
            and rounds == report["rounds"] and initial - count == report["remaining"], "totals")
    return dict(witnesses=count, rounds=rounds, remaining=initial-count,
                evidence_sha256=digest(evidence.read_bytes()),
                scope="Dual replay and acyclic provenance, conditional on the seed inventory.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("schedule", type=Path)
    p.add_argument("seed", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--audit", action="store_true")
    p.add_argument("--depth", type=int, choices=(2, 3, 4, 5), default=2)
    p.add_argument("--seed-cache", type=Path)
    p.add_argument("--fast-seed", action="store_true")
    p.add_argument("--rewrite", type=int, choices=range(7), default=0)
    a = p.parse_args()
    if a.audit:
        print(json.dumps(audit(a.schedule, a.seed, a.output, a.seed_cache), indent=2))
    else:
        run(a.schedule, a.seed, a.output, a.depth, a.seed_cache, a.rewrite, a.fast_seed)
