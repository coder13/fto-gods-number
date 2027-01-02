"""Audit two orders of the existing universal corner bank and B trits."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import identity, solved, play, step  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lean-output", type=Path)
    args = parser.parse_args()
    source = ROOT / "upper/construct23/universal-corners/closed.tsv"
    raw = source.read_bytes()
    bank = []
    for line in raw.decode().splitlines():
        key, encoded = line.split("\t")
        word = [int(c, 16) for c in encoded]
        action = bytes.fromhex(key) + identity[24:]
        if play(identity, word) != action or len(word) > 23:
            raise ValueError("bank action or cost mismatch")
        bank.append((word, action))
    if len(bank) != 725:
        raise ValueError("unexpected bank size")
    trits = []
    for t in range(81):
        word = []
        for j, face in enumerate((3, 4, 6, 7)):
            digit = t // 3**j % 3
            if digit:
                word.append(face if digit == 1 else face ^ 8)
        trits.append((word, play(identity, word)))
    if len({p[24:36] for _, p in trits}) != 81:
        raise ValueError("trit edge collision")
    orders = [{}, {}]
    for word, action in bank:
        for tw, tp in trits:
            cost = len(word) + len(tw)
            if cost > 23:
                continue
            for table, state, route in (
                (orders[0], step(step(solved, action), tp), word + tw),
                (orders[1], step(step(solved, tp), action), tw + word),
            ):
                if state not in table or cost < len(table[state]):
                    table[state] = route
    first, second = orders
    fresh = second.keys() - first.keys()
    both = dict(first)
    for state, word in second.items():
        if state not in both or len(word) < len(both[state]):
            both[state] = word
    sample = sorted(fresh, key=lambda s: hashlib.sha256(s).digest())[:32]
    for s in sample:
        if play(solved, second[s]) != s:
            raise ValueError("fresh witness replay mismatch")
    if args.lean_output:
        entries = []
        for s in sample[:8]:
            word = ", ".join(map(str, second[s]))
            values = ", ".join(map(str, s))
            entries.append(f"  ([{word}], [{values}])")
        args.lean_output.write_text("""import TritOwnership

/-! Generated physical witness sample from trit_corner_bank.py. -/
namespace Fto.Construct23.TritCornerSample
open Fto
open Fto.Construct23.TritOwnership

def samples : List (List Move × List Nat) := [
""" + ",\n".join(entries) + """
]

set_option maxHeartbeats 8000000 in
theorem checked : ∀ r ∈ samples, r.1.length ≤ 23 ∧
    ∀ i : Site, run solved r.1 i = (r.2[i.val]?).getD 0 := by
  decide +kernel

set_option maxHeartbeats 8000000 in
theorem checked_distinct : ∀ a ∈ samples, ∀ b ∈ samples, a ≠ b →
    ∃ i : Site, (a.2[i.val]?).getD 0 ≠ (b.2[i.val]?).getD 0 := by
  decide +kernel

theorem sample_covered (r : List Move × List Nat) (hr : r ∈ samples) :
    within (fun i => (r.2[i.val]?).getD 0) 23 := by
  have eq : run solved r.1 = (fun i => (r.2[i.val]?).getD 0) :=
    funext (checked r hr).2
  have start : within solved 0 := ⟨[], by decide, ⟨0, by
    funext i
    have h : ∀ j : Site, solved j =
        solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
    exact h i⟩⟩
  have h := within_run start r.1
  rw [Nat.zero_add, eq] at h
  exact weaken h (checked r hr).1
end Fto.Construct23.TritCornerSample
""")
    report = {
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "scope": "fixed solved coloured state; physical states, no symmetry credit",
        "bank_words_replayed": len(bank),
        "trits": len(trits),
        "bank_then_trit": len(first),
        "trit_then_bank": len(second),
        "union": len(both),
        "fresh_reverse_order": len(fresh),
        "union_min_supplied_cost_histogram": dict(sorted(Counter(map(len, both.values())).items())),
        "fresh_replay_sample": [
            {"state": s.hex(), "word": "".join(format(m, "x") for m in second[s])}
            for s in sample
        ],
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
