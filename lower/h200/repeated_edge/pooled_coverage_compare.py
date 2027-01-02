"""Compare exact conditional target sets on a frozen pooled schedule."""
import argparse
import json
from pathlib import Path

from pooled_two_turn_closure import digest, require
from pooled_fast_seed import load_fast
from pooled_seed_cache import load_or_build


def keys(report):
    result = {(p["target"], p["corner"]) for p in report["proofs"]}
    require(len(result) == len(report["proofs"]), "duplicate target")
    return result


def main(schedule, seed, evidence, baseline, earlier, cache):
    report = json.loads(evidence.read_text())
    base = json.loads(baseline.read_text())
    old = json.loads(earlier.read_text())
    require(report["schedule_sha256"] == digest(schedule.read_bytes()) and
            report["seed_sha256"] == digest(seed.read_bytes()) and
            base["report_sha256"] == digest(schedule.read_bytes()), "bindings")
    bodies, available, domains, initial = load_or_build(cache, schedule, seed, load_fast)
    previous = {b["source"] for b in old["bodies"]}
    require(previous <= bodies.keys(), "earlier stage")
    x, y = keys(report), keys(base)
    for n, k in x | y:
        require(k in domains[n] and k not in available[n], "target domain")
    before = {n: len(domains[n] - available[n].keys()) for n in bodies}
    after = before.copy()
    for n, _ in x:
        after[n] -= 1
    require(sum(before.values()) == initial and sum(after.values()) == report["remaining"],
            "totals")
    fresh = bodies.keys() - previous
    return dict(initial=initial, verified_targets=len(x), baseline_targets=len(y),
                overlap=len(x & y), additional=len(x - y), baseline_only=len(y - x),
                remaining=sum(after.values()),
                newly_complete=sorted(n for n in bodies if before[n] and not after[n]),
                remaining_families=sum(v > 0 for v in after.values()),
                new_families=len(fresh), new_family_initial=sum(before[n] for n in fresh),
                new_family_resolved=sum(n in fresh for n, _ in x),
                new_family_remaining=sum(after[n] for n in fresh),
                scope="Conditional canonical targets in the frozen schedule; new families are a selected extension, not a uniform holdout.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("schedule", "seed", "evidence", "baseline", "earlier", "cache"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    print(json.dumps(main(a.schedule, a.seed, a.evidence, a.baseline, a.earlier, a.cache), indent=2))
