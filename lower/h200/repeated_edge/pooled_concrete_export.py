"""Export explicit pooled targets as unconditional Lean within-23 proofs."""
import argparse
import json
from pathlib import Path

from pooled_two_turn_closure import corner_tree, decode, digest, play, frames, require
from dual_replay import DualVerifier


def main(schedule, seed, evidence, output):
    report = json.loads(schedule.read_text())
    data = json.loads(evidence.read_text())
    require(data["schedule_sha256"] == digest(schedule.read_bytes()) and
            data["seed_sha256"] == digest(seed.read_bytes()), "input binding")
    bodies = {r["source"]: bytes.fromhex(r["body"]) for r in report["bodies"]}
    corners = sorted(corner_tree())
    stage = report["stage"]
    lines = ["import Fto.Model", "", f"namespace Fto.PooledIndexed{stage}",
             "open Fto", "set_option maxHeartbeats 1000000000",
             "set_option maxRecDepth 8192"]
    seen = set()
    with DualVerifier() as verifier:
        for j, proof in enumerate(data["proofs"]):
            key = proof["target"], proof["corner"]
            require(key not in seen, "duplicate target")
            seen.add(key)
            state = corners[key[1]] + bodies[key[0]]
            word = decode(proof["scramble"])
            require(len(word) <= 23 and play(state, word) in frames, "native replay")
            verifier.add(state, word)
            frame = frames.index(play(state, word))
            literal = hex(int.from_bytes(state, "little"))
            moves = "[" + ",".join(map(str, word)) + "]"
            lines.append(f"""
theorem target{j} : within (readSite {literal}) 23 := by
  refine ⟨{moves}, by decide, ?_⟩
  refine ⟨{frame}, ?_⟩
  have h : ∀ i : Site, run (readSite {literal}) {moves} i =
      solved (Fin.ofNat 60 (readSite (frameRow {frame}) i)) := by
    decide +kernel
  exact funext h
""")
        require(verifier.verify() == len(seen) == data["added"], "dual count")
    lines += [f"#print axioms target{j}" for j in range(len(seen))]
    lines += [f"end Fto.PooledIndexed{stage}", ""]
    with output.open("x") as f:
        f.write("\n".join(lines))
    return dict(targets=len(seen), lean_sha256=digest(output.read_bytes()),
                scope="Concrete target bounds; no claim about omitted states.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("schedule", "seed", "evidence", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    print(json.dumps(main(a.schedule, a.seed, a.evidence, a.output), indent=2))
