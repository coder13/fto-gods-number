"""Regenerate the five-probe ordering certificate and its check groups.

Pass the Lean executable as argv[1]. LEAN_PATH must include the built Fto
library. The evaluator supplies hints only. FingerprintGroup*.lean checks
every entry independently in the Lean kernel.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
EVAL = """
import Fto.HA
open Fto Fto.Algebra
def probes : Fin 5 → Fin 3 × Tip :=
  fun j => ([(1,6),(1,9),(0,4),(0,1),(1,11)] : List (Fin 3 × Tip)).getD j.val (0,0)
def code (f : Tip → Tip) : Nat :=
  let k := fun j => (tipSite (probes j).1 (f (probes j).2)).val / 2
  k 0 + 16 * (k 1 + 16 * (k 2 + 16 * (k 3 + 16 * k 4)))
#eval do
  for i in [:11520] do
    IO.println s!"{i} {code (Shell.perm (Fin.ofNat 11520 i))}"
"""


def main():
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "Keys.lean"
        source.write_text(EVAL)
        result = subprocess.check_output(
            [sys.argv[1], "-j1", str(source)], text=True, env=os.environ
        )
    rows = [tuple(map(int, line.split())) for line in result.splitlines()]
    assert [i for i, _ in rows] == list(range(11520))
    assert len({k for _, k in rows}) == 11520
    order = [i for i, _ in sorted(rows, key=lambda row: row[1])]
    rank = [0] * len(order)
    for j, i in enumerate(order):
        rank[i] = j
    data = (
        "/-! Generated ordering certificate. Values are checked against physical shell keys. -/\n"
        "namespace Fto.Construct23.FingerprintData\n"
    )
    for name, values in (("order", order), ("rank", rank)):
        chunks = [
            sum(v << (14 * j) for j, v in enumerate(values[i:i+64]))
            for i in range(0, len(values), 64)
        ]
        data += "def " + name + " : List Nat := [\n"
        data += ",\n".join(map(hex, chunks)) + "\n]\n"
    data += "end Fto.Construct23.FingerprintData\n"
    (HERE / "FingerprintData.lean").write_text(data)

    for group in range(12):
        source = """import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
"""
        for j in range(15):
            n = group * 15 + j
            source += f"theorem check{n} : Check {n} := by decide +kernel\n"
        source += (
            f"theorem group{group} (n : Nat) (lo : {group*15} ≤ n) "
            f"(hi : n < {(group+1)*15}) : Check n := by\n"
        )
        source += "  have h : " + " ∨ ".join(
            f"n = {group*15+j}" for j in range(15)
        ) + " := by omega\n"
        source += "  rcases h with " + " | ".join(["h"] * 15) + "\n"
        for j in range(15):
            source += f"  · exact h ▸ check{group*15+j}\n"
        source += "end Fto.Construct23.FingerprintOrdering\n"
        (HERE / f"FingerprintGroup{group}.lean").write_text(source)


if __name__ == "__main__":
    main()
