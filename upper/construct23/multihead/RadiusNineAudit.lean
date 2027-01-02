import Fto.Thin
import Std

/-! Executable audit of the radius-nine coordinates for the two long heads.
    This checks coordinate completeness only. It is not a kernel proof of the
    physical repairs. Run with the path to extra-shell.tsv as the argument. -/
open Fto Fto.Algebra Fto.Shell

def encodeCorner (f : Tip → Tip) : Nat :=
  (List.finRange 12).foldl (fun n i => n + (f i).val * 16^i.val) 0

def main (args : List String) : IO Unit := do
  let path :: _ := args | throw (IO.userError "expected extra-shell.tsv path")
  let lines ← IO.FS.lines path
  let mut corners : Std.HashMap Nat Nat := {}
  for i in [:11520] do
    corners := corners.insert (packed (Fin.ofNat 11520 i)) i
  let mut sets : Std.HashMap String (Std.HashSet (Nat × Nat)) := {}
  for line in lines do
    let cols := line.splitOn " "
    if cols[1]! == "10292937" || cols[1]! == "7903032" then
      let x : List Shift := cols[2]!.toList.map
        (fun ch => Fin.ofNat 8 ("3476bcfe".toList.idxOf ch))
      let some c := corners[encodeCorner (cWord x)]?
        | throw (IO.userError "unrecognized corner action")
      let key := cols[1]!
      let old := sets[key]?.getD {}
      if old.contains (c, (eWord x).val) then
        throw (IO.userError "duplicate coordinate")
      sets := sets.insert key (old.insert (c, (eWord x).val))
  for key in ["10292937", "7903032"] do
    let some found := sets[key]? | throw (IO.userError "missing key")
    let mut holes := 0
    for i in [:11520] do
      let bits := reach (Fin.ofNat 11520 i)
      for e in [:81] do
        if !(bits.testBit (81*9+e)) then
          holes := holes + 1
          if !found.contains (i,e) then
            throw (IO.userError s!"{key}: missing ({i},{e})")
    if found.size != holes then
      throw (IO.userError s!"{key}: unexpected extra coordinates")
    IO.println s!"{key}: {holes} radius-nine holes matched"
