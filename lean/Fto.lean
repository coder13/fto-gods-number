import Fto.Reduction
import Fto.Counting
import Fto.Exceptions

namespace Fto
/-- The explicit 26-move certificates discharge the direct branch once
the computational comparison with the simultaneous depth-11 set is supplied.
The final premise (22 moves) is the main unsolved search problem. -/
theorem conditional32 (a : Atlas)
    (hl : a.lifts) (hd : a.descent) (hc : a.filterOK)
    (identified : ∀ s, legal s → a.exceptional s → Orbit.From Replay.representative s)
    (base : a.finish (fun _ => True) 23)
    (improvement : a.finish Atlas.chosen 22) : upper 32 :=
  a.reduce32 hl hd hc
    (fun s hs he => weaken (Replay.exceptions s (identified s hs he)) (by decide))
    base improvement
end Fto

#print axioms Fto.undo_step
#print axioms Fto.triple_step
#print axioms Fto.Selection.minimumWeight
#print axioms Fto.Selection.minimumCount
#print axioms Fto.Atlas.route
#print axioms Fto.Replay.exceptions
#print axioms Fto.Counting.residual
#print axioms Fto.conditional32
