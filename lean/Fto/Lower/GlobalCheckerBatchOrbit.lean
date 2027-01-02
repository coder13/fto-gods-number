import Fto.Lower.GlobalCheckerBatch
import Fto.Lower.GlobalCheckerOrbit

/-! Lift packed lane certificates to the explicit block equivalence. -/
namespace Fto.Lower.GlobalCheckerBatchOrbit
open Fto Fto.Sliced Fto.Algebra Fto.Lower.FamilyWaveOffsets
open Fto.Lower.GlobalCheckerBBridge Fto.Lower.GlobalCheckerBatch
open Fto.Lower.GlobalCheckerCornerCriterion Fto.Lower.GlobalCheckerOrbit

theorem blockLane {n : Nat} (r t : Fin 12) (u v : List Nat) (d : List Shift)
    (ulen : u.length ≤ 13) (vlen : v.length ≤ 13)
    (same : ∀ j : Site,
      walk n r (u ++ fixed n (d.map bMove)) j.val = walk n t v j.val)
    (different : ¬ exceptional (cWord d)) (i : Fin n) {x : State}
    (hx : block (run (Fto.Orbit.frame r) (decode i.val u)) x) : within x 23 :=
  coverBlock (coverLane r t u v d ulen vlen same different i) hx

end Fto.Lower.GlobalCheckerBatchOrbit
