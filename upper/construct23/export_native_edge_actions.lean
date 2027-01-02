import Fto.Symmetry
open Fto

def main : IO Unit := do
  for r in [:12] do
    for c in [:48] do
      let g : Symmetry.Index := (Fin.ofNat 12 r, Fin.ofNat 48 c)
      let p := String.intercalate "," ((List.range 12).map fun j =>
        toString ((Symmetry.pos g (Fin.ofNat 60 (24+j))).val - 24))
      let q := String.intercalate "," ((List.range 12).map fun j =>
        toString (Symmetry.col g (24+j) - 24))
      IO.println s!"{r}\t{c}\t{p}\t{q}"
