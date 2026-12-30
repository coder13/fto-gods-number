import Fto.RareSlots
import Fto.ElevenGraph
import Fto.ResidualGraph
import Fto.JoinProofRare
import Fto.EntranceChecksRare

namespace Fto.Physical.ProductGraph
open Projection SingleSide

set_option maxHeartbeats 6000000

theorem rareSound : ResidualGraph.Sound Join.JRare.index := by
  refine ⟨?_,Join.JRare.verified,Family.rare_second_of_act⟩
  decide +kernel

/-- Give the three exceptional slots the largest rank. Other ranks
are upper budgets and may be supplied by any certified descent table. -/
def budget (d : Slot → Fin 11) (q : Slot) : Fin 12 :=
  if q = 4121835715 ∨ q = 4124943795 ∨ q = 4127405819 then 11
  else ⟨(d q).val,by omega⟩

theorem lastRank {d : Slot → Fin 11} {q} (h : (budget d q).val = 11) :
    q = 4121835715 ∨ q = 4124943795 ∨ q = 4127405819 := by
  unfold budget at h
  split at h
  · assumption
  · simp only at h
    omega

abbrev classifier (e : E → State) (d : Slot → Fin 11) :=
  graph CentreGraph.state e (budget d)

theorem covers {e : E → State} {d : Slot → Fin 11}
    (edges : EdgeChecks e) (small : ∀ i, Small (e i)) (agreement : RareEdges e) :
    Checked (classifier e d) := by
  apply checked CentreGraph.checked edges CentreGraph.small small
  apply Eleven.eleven (fun _ h => lastRank h) _ _
    agreement.at56515 agreement.at207795 agreement.at2669819
  · unfold sameCentre; decide +kernel
  · unfold sameCentre; decide +kernel

/-- The classifier may defer the fifteen expensive depth-ten slots to
the same finite join as the three depth-eleven slots. Every remaining
rank-ten slot is covered by a single-side argument. -/
theorem classifier32 {e : E → State} {d : Slot → Fin 11}
    (edges : EdgeChecks e) (small : ∀ i, Small (e i)) (agreement : RareEdges e)
    (descent : Descent (classifier e d))
    (base : ∀ j b s, legal s → canon (b,s) = target j → within s 23)
    (ten : ∀ q, (budget d q).val = 10 → q ∉ rareSlots →
      Fibre32 ((classifier e d).rep q)) : upper 32 := by
  apply ResidualGraph.reduce32 rareSound (covers edges small agreement)
    descent base rareSlots (rareListed _ agreement) _ ten
  intro q h
  rcases lastRank (d := d) h with rfl | rfl | rfl <;> decide +kernel

end Fto.Physical.ProductGraph
