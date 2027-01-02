import Fto.Symmetry
open Fto

def main : IO Unit := do
  for r in List.finRange 12 do
    for c in List.finRange 48 do
      let a : Symmetry.Index := (r,c)
      IO.println (String.intercalate "\t" [toString r.val,toString c.val,
        String.intercalate "," ((List.finRange 60).map fun i => toString (Symmetry.pos a i).val),
        String.intercalate "," ((List.finRange 60).map fun i => toString (Symmetry.col a i.val))])
