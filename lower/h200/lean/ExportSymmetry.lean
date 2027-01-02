import Fto.Symmetry
open Fto
def main : IO Unit := do
  for r in [:12] do
    for c in [:48] do
      let a : Symmetry.Index := (Fin.ofNat 12 r, Fin.ofNat 48 c)
      let p := (List.finRange 60).map fun i => (Symmetry.pos a i).val
      let q := (List.range 60).map fun i => Symmetry.col a i
      IO.println (String.intercalate " " [toString r, toString c,
        String.intercalate "," (p.map toString), String.intercalate "," (q.map toString)])
