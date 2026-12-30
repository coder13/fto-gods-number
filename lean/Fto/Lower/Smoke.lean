import Fto.Lower

/-! Standalone runtime cross-check of the H200 example, independent of
the CUDA projections and filters. Run with lake env lean --run Fto/Lower/Smoke.lean.
These runtime tests are not premises of any theorem. -/
open Fto Fto.Lower

def main : IO Unit := do
  let base : List Move := [0,2,1]
  let s := run solved base
  let pass := fun (_ : Nat) (_ : State) => true
  let same := fun (x y : State) => (List.finRange 60).all fun i => x i == y i
  let reported := fun k => same k (corners s)
  unless audit pass reported 4 (body s) [] do
    throw (IO.userError "base 021 has an unexpected corner hit through depth 4")
  unless same (run s (undo base)) (Orbit.frame 0) do
    throw (IO.userError "inverse of 021 did not reach frame 0")
  if audit pass (fun _ => false) 3 (body s) [] then
    throw (IO.userError "checker accepted an empty report despite a depth-3 hit")
  let alternate := run solved (seed ++ base)
  unless same (body alternate) (body s) && !reported (corners alternate) do
    throw (IO.userError "seed did not give an uncovered legal corner row")
  IO.println "base 021 through depth 4: one covered row; empty report rejected; alternate witness checked"
