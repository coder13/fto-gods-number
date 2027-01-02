import ProjectedTarget
import B03SupplyOutside
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ProjectedHead Fto.Construct23.ProjectedPalette
open Fto.Construct23.B03SupplyOutside
#eval do
  let out ← IO.FS.Handle.mk "upper/construct23/fiber12-input.txt" .write
  let arr := fun (f : Site → Nat) => (List.finRange 60).map f
  out.putStrLn (reprStr (arr fun i => (run (chosenTarget 16) [2,6,10]) i))
  out.putStrLn (reprStr (arr fun i => frame i))
  for j in List.finRange 15 do
    out.putStrLn (reprStr (arr fun i => source j i))
  for m in List.finRange 8 do
    out.putStrLn (reprStr (arr fun i => (src (bmove m) i).val))
  out.putStrLn (reprStr (arr fun i => (Symmetry.pos selector i).val))
  out.putStrLn (reprStr ((List.finRange 60).map fun i : Site => Symmetry.col selector i.val))
  for m in headWord do
    out.putStrLn (reprStr (arr fun i => (src m i).val))
  out.putStrLn (reprStr (arr fun i => Fto.Construct23.ProjectedTarget.encode (source 1) i))
  out.putStrLn (reprStr (arr fun i => Fto.Construct23.ProjectedTarget.decode (run (chosenTarget 16) [2,6,10]) i))
  let orbit ← IO.FS.Handle.mk "upper/construct23/fiber12-b03-centers.txt" .write
  for r in List.finRange 12 do
    for c in List.finRange 48 do
      let s := Symmetry.act (r,c) Fto.Construct23.B03Puncture.b03
      orbit.putStrLn (String.intercalate "," ((((List.finRange 60).drop 36).map s).map toString))
