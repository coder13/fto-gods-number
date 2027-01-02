"""Audit Pi177's frozen repair words and emit per-family Lean certificates."""
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import identity, moves, play  # noqa: E402

DATA = Path(__file__).with_name("pi177")
HASHES = {
    "bags.json": "953d8e74453101f41a94d8735820433fbac1bd8647c82889157c6f4e3cb167df",
    "heads.json": "41270c46a765d7891b8c7da937b7b5d6441aa5c0af7e1389ca0391cc398f392a",
    "repairs.tsv": "e7eefe7d2e7f802cab7a5985293b6e38e57af2db6fff064535c498a98433a7bc",
    "certificates.json": "6ddcab400809b105d6f45c8720d1a46b32d41d704c9cb488e277bfd9b78b0f5d",
}


def action(w):
    return play(identity, [int(c, 16) for c in w])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checker_factors():
    # Match Pi177's breadth-first indexing, including signed generator order.
    signed = (3, 4, 6, 7, 11, 12, 14, 15)
    core_sites = set(range(24)) | {36 + 3*f + j for f in (0, 1, 2, 5) for j in range(3)}
    rest_sites = set(range(60)) - core_sites

    def enumerate_factor(sites):
        generators = [bytes(m[i] if i in sites else i for i in range(60)) + bytes(196)
                      for m in (moves[j] for j in signed)]
        rows, seen = [identity], {identity}
        for row in rows:
            for g in generators:
                nxt = row.translate(g)
                if nxt not in seen:
                    seen.add(nxt)
                    rows.append(nxt)
        return rows

    core, trit = enumerate_factor(core_sites), enumerate_factor(rest_sites)
    require(len(core) == 11520 and len(trit) == 81, "checker factor size")
    return core, trit


def audit():
    for name, digest in HASHES.items():
        require(hashlib.sha256((DATA / name).read_bytes()).hexdigest() == digest,
                "changed frozen input: " + name)
    bags = json.loads((DATA / "bags.json").read_text())
    heads = json.loads((DATA / "heads.json").read_text())
    certificates = {r["v"]: r for r in json.loads((DATA / "certificates.json").read_text())}
    require(len(bags) == len(certificates) == 16 and len(heads) == len(set(heads)) == 112,
            "family counts")
    core, trit = checker_factors()
    rows = defaultdict(list)
    ranks, costs, suffixes = defaultdict(set), Counter(), {}
    lines = (DATA / "repairs.tsv").read_text().splitlines()
    require(lines[0].split() == ["V", "pre", "rank", "goal_raw", "repair", "cost"], "header")
    for line in lines[1:]:
        v, pre, rank, raw, repair, cost = line.split()
        pre = "" if pre == "-" else pre
        rank, cost = int(rank), int(cost)
        require(v in bags and pre in certificates[v]["repairs"], "unknown family or prefix")
        require(rank not in ranks[v, pre], "duplicate rank")
        ranks[v, pre].add(rank)
        require(rank in certificates[v]["holes"] and
                certificates[v]["repairs"][pre][str(rank)] == repair, "receipt mismatch")
        require(raw.startswith(pre + v) and len(raw) in (15 + len(pre), 16 + len(pre)),
                "raw prefix or cost")
        suffix = raw[len(pre + v):]
        require(0 <= rank < 933120 and action(suffix) ==
                core[rank // 81].translate(trit[rank % 81] + bytes(196)),
                "rank does not match full checker action")
        require(suffixes.setdefault((v, rank), suffix) == suffix, "rank suffix mismatch")
        require(len(repair) == cost <= 14 + len(pre) and action(raw) == action(repair),
                "physical word mismatch")
        rows[v].append((raw, repair, 14 + len(pre)))
        costs[cost] += 1
    for v, ws in bags.items():
        require(len(ws) == 9 and v in ws, "bag size")
        require(len(certificates[v]["holes"]) == len(set(certificates[v]["holes"])) == 16,
                "hole list size")
        require(len(ranks[v, ""]) == 8, "unprefixed repair count")
        for m in ("3", "4", "6", "7", "b", "c", "e", "f"):
            require(ranks[v, m] == set(certificates[v]["holes"]), "incomplete full repair")
        require(len(rows[v]) == 136, "family row count")
    require(all(h[1:] in bags and len(h) == 7 for h in heads), "head scope")
    require(len({action(s) for (v, _), s in suffixes.items() if v == min(bags)}) == 16,
            "collapsed rank suffixes")
    return rows, costs


def lean_family(v, rows):
    pairs = []
    for raw, repair, budget in rows:
        a = ", ".join(str(int(c, 16)) for c in raw)
        b = ", ".join(str(int(c, 16)) for c in repair)
        pairs.append(f"  ([{a}], [{b}], {budget})")
    return """import TritOwnership
/-! Generated Pi177 labelled word equalities, family """ + v + """. -/
namespace Fto.Construct23.Pi177.F_""" + v + """
open Fto TritOwnership

def receipts : List (List Move × List Move × Nat) := [
""" + ",\n".join(pairs) + """
]

set_option maxRecDepth 100000 in
set_option maxHeartbeats 8000000 in
theorem checked : ∀ r ∈ receipts, r.2.1.length ≤ r.2.2 ∧
    ∀ i : Site, run (fun j => j.val) r.1 i = run (fun j => j.val) r.2.1 i := by
  decide +kernel

private theorem relabel (f : Nat → Nat) (s : State) (w : List Move) :
    run (fun i => f (s i)) w = (fun i => f (run s w i)) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

theorem covered (r : List Move × List Move × Nat) (hr : r ∈ receipts)
    (s : State) (n : Nat) (hs : within s n) :
    within (run s r.1) (n + r.2.2) := by
  let f : Nat → Nat := fun j => s (Fin.ofNat 60 j)
  have hs' : (fun i : Site => f i.val) = s := by
    funext i
    exact congrArg s (Fin.ext (Nat.mod_eq_of_lt i.isLt))
  have he : run s r.1 = run s r.2.1 := by
    have h := congrArg (fun x : State => fun i => f (x i))
      (funext (checked r hr).2)
    rw [← relabel f (fun i => i.val), ← relabel f (fun i => i.val), hs'] at h
    exact h
  have h := within_run hs r.2.1
  rw [← he] at h
  exact weaken h (Nat.add_le_add_left (checked r hr).1 n)
end Fto.Construct23.Pi177.F_""" + v + """
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lean-family", type=int)
    parser.add_argument("--lean-output", type=Path)
    parser.add_argument("--lean-dir", type=Path)
    args = parser.parse_args()
    rows, costs = audit()
    if args.lean_dir:
        args.lean_dir.mkdir(parents=True, exist_ok=True)
        for v in sorted(rows):
            (args.lean_dir / ("F_" + v + ".lean")).write_text(lean_family(v, rows[v]))
    if args.lean_family is not None:
        require(args.lean_output is not None, "missing Lean output path")
        v = sorted(rows)[args.lean_family]
        args.lean_output.write_text(lean_family(v, rows[v]))
    args.output.write_text(json.dumps({
        "inputs": HASHES, "families": len(rows), "full_prefixed_repairs": 128,
        "word_equalities": sum(map(len, rows.values())),
        "cost_histogram": dict(sorted(costs.items())),
        "scope": "native full-site word equality and supplied cost; hole sets from Pi177",
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
