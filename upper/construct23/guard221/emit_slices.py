"""Emit named physical side slices from the frozen native plan.

Usage: python3 emit_slices.py COLOR_ORBITS_JSON OUTPUT_LEAN
"""
import json
import sys
from pathlib import Path

plan = json.loads(Path(sys.argv[1]).read_text())
rows = [(r["side"],bytes.fromhex(o["representative"]))
        for r in plan["rows"] for o in r["color_orbits"]]
assert len(rows) == len(set(rows)) and rows
name = sys.argv[3] if len(sys.argv) > 3 else "Guard221Slices"
assert name.isidentifier()
n = len(rows)
out = ["import Guard221Symmetry", "", f"namespace Fto.Construct23.{name}",
       "open Fto.Construct23.Guard221Symmetry", "",
       f"def slices (i : Fin {n}) : Slice :=",
       "  let row := (["]
for side,colors in rows:
    assert len(colors) == 12
    out.append(f"    ({str(bool(side)).lower()}, ({list(colors)} : List Nat)),")
out += ["  ] : List (Bool × List Nat)).getD i.val (false, [])",
        "  ⟨row.1, fun j => row.2.getD j.val 0⟩", "",
        "theorem upper_from_slices", 
        "    (solve : ∀ i s, Fto.legal s → sliceMatch (slices i) s → Fto.within s 21)",
        "    (access : ∀ s, Fto.legal s → ∃ w : List Fto.Move, w.length ≤ 2 ∧",
        f"      ∃ a b : Fto.Symmetry.Index, ∃ i : Fin {n},",
        "        sliceMatch (slices i) (Fto.Symmetry.act b (Fto.Symmetry.act a (Fto.run s w)))) :",
        "    Fto.upper 23 := upper_of_transported_slices slices solve access",
        "", "#print axioms upper_from_slices", f"end Fto.Construct23.{name}"]
out[3] = "open Fto.Construct23.Guard221Symmetry"
out[2] = f"namespace Fto.Construct23.{name}"
Path(sys.argv[2]).write_text("\n".join(out)+"\n")
