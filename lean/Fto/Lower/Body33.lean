import Fto.Lower.HalfStarts
import Fto.Examples.BodyOrbit
import Fto.Examples.Neighbore0c2bd91d7f1238b

/-! Two checks of exactly the same case-33 family. Each proof can be
used without the other, and neither takes a hypothesis about a search. -/
namespace Fto.Lower.Body33
open Fto.Examples Fto.Fibre

theorem same : BodyOrbit.base = Neighbore0c2bd91d7f1238b.base := rfl

theorem identifies : sameBase HalfCases.t33 BodyOrbit.base := by
  unfold sameBase
  decide +kernel

theorem compact {s : State} (hs : legal s) (hb : sameBase s HalfCases.t33) :
    within s 23 :=
  BodyOrbit.complete hs (fun i h => (hb i h).trans (identifies i h))

theorem full {s : State} (hs : legal s) (hb : sameBase s HalfCases.t33) :
    within s 23 :=
  Neighbore0c2bd91d7f1238b.covered hs
    (by rw [← same]; exact fun i h => (hb i h).trans (identifies i h))

#print axioms compact
#print axioms full
end Fto.Lower.Body33
