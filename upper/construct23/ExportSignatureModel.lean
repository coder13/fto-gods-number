import CyclicPrefixForest
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.WeakSliceCore Fto.Construct23.CyclicPrefixForest

private def row (xs : List Nat) := String.intercalate "," (xs.map toString)

/-- Export the physical tables for untrusted prefix selection.
    The kernel independently checks the resulting manifest. -/
def main (args : List String) : IO Unit := do
  let [dir] := args | throw (IO.userError "expected an existing output directory")
  let moves := (List.finRange 16).map fun m =>
    row ((List.finRange 60).map fun i => (src m i).val)
  let tips := (List.finRange 3).map fun r =>
    row ((List.finRange 12).map fun i => (bTip r i).val)
  let rings := (List.finRange 4).flatMap fun f =>
    (List.finRange 3).map fun i => (bRing f i).val
  IO.FS.writeFile (dir ++ "/model.txt")
    (String.intercalate "\n" (moves ++ tips ++ [row rings,
      row ((List.finRange 60).map fun i => solved i)]))
  IO.FS.writeFile (dir ++ "/prefixes.txt")
    (String.intercalate "\n" (allPrefixes.map fun (w : List Move) => row (w.map Fin.val)))
