"""Check full-site action equality for every recorded pooled transfer."""
import argparse
import json
from itertools import groupby
from pathlib import Path

from pooled_two_turn_closure import (ACTIONS, RENAMES, decode, digest, load_seed,
                                     play, identity, require)
from pooled_seed_cache import load_or_build


def lean_list(word):
    return "[" + ", ".join(str(m) for m in word) + "]"


def main(schedule, seed, evidence, cache, lean, lean_all=None):
    report = json.loads(evidence.read_text())
    require(report["schedule_sha256"] == digest(schedule.read_bytes()) and
            report["seed_sha256"] == digest(seed.read_bytes()), "input binding")
    bodies, available, _, _ = load_or_build(cache, schedule, seed, load_seed)
    count = 0
    sample = None
    examples = []
    for _, group in groupby(report["proofs"], key=lambda p: p["round"]):
        pending = {}
        for proof in group:
            d, k = proof["target"], proof["corner"]
            n, i, g = proof["source"], proof["source_corner"], proof["action"]
            require(i in available[n] and k not in available[d] and (d, k) not in pending,
                    "dependency")
            inverse = [0] * 16
            for m, x in enumerate(RENAMES[g]):
                inverse[x] = m
            word = tuple(inverse[m] for m in available[n][i])
            route, solution = tuple(proof["route"]), decode(proof["scramble"])
            require(len(solution) <= 23 and
                    play(identity, route + word) == play(identity, solution), "action equality")
            if sample is None:
                sample = (route, word, solution)
            examples.append((route, word, solution))
            pending[d, k] = solution
            count += 1
        for (d, k), w in pending.items():
            available[d][k] = w
    require(count == report["added"] and sample is not None, "count")
    if lean:
        q, w, sol = sample
        lean.write_text("""import Fto.Lower.PermutationTransfer

namespace Fto.PooledActionExample
open Fto.PermutationTransfer
set_option maxHeartbeats 1000000000
def route : List Move := %s
def source : List Move := %s
def solution : List Move := %s

theorem example_transfer (s : State) (h : goal (run s (route ++ source))) :
    within s 23 :=
  rewrite23 route source solution [] h (by
    apply funext
    have h : ∀ i : Site, run track (route ++ source) i = run track (solution ++ []) i := by
      decide +kernel
    exact h) (by decide)

#print axioms example_transfer
end Fto.PooledActionExample
""" % (lean_list(q), lean_list(w), lean_list(sol)))
    if lean_all:
        parts = ["import Fto.Lower.PermutationTransfer\n\n"
                 "namespace Fto.PooledActions\nopen Fto.PermutationTransfer\n"
                 "set_option maxHeartbeats 1000000000\n"]
        for n, (q, w, sol) in enumerate(examples):
            parts.append(f"""
def route{n} : List Move := {lean_list(q)}
def source{n} : List Move := {lean_list(w)}
def solution{n} : List Move := {lean_list(sol)}
theorem transfer{n} (s : State) (h : goal (run s (route{n} ++ source{n}))) :
    within s 23 :=
  rewrite23 route{n} source{n} solution{n} [] h (by
    apply funext
    have h : ∀ i : Site, run track (route{n} ++ source{n}) i =
        run track (solution{n} ++ []) i := by
      decide +kernel
    exact h) (by decide)
""")
        parts.append("\n#print axioms transfer0\nend Fto.PooledActions\n")
        lean_all.write_text("".join(parts))
    return dict(full_site_equalities=count, evidence_sha256=digest(evidence.read_bytes()),
                scope="Native action equality for each transfer; the generated Lean example is one instance.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("schedule", "seed", "evidence", "cache"):
        p.add_argument(name, type=Path)
    p.add_argument("--lean", type=Path)
    p.add_argument("--lean-all", type=Path)
    a = p.parse_args()
    print(json.dumps(main(a.schedule, a.seed, a.evidence, a.cache, a.lean, a.lean_all), indent=2))
