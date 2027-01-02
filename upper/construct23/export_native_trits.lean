import TritOwnership
open Fto Fto.Construct23.TritOwnership

def main : IO Unit := do
  for t in [:81] do
    let w := word (Fin.ofNat 81 t)
    let ms := String.intercalate "," (w.map fun m => toString m.val)
    let p := String.intercalate "," ((List.finRange 60).map fun i =>
      toString (run (fun j => j.val) w i))
    IO.println s!"{t}\t{ms}\t{p}"
