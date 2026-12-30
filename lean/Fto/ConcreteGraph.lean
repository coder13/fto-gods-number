import Fto.Classifier32
import Fto.EdgeCodec

namespace Fto.Physical.ProductGraph
open Projection SingleSide
set_option maxHeartbeats 12000000
set_option maxRecDepth 8192

private theorem matchOfEq {x : Nat} {i : E}
    (h : ∀ j, edge j → rareEdge x j = EdgeCodec.state i j) :
    Match (rareEdge x) (EdgeCodec.state i) :=
  ⟨fun _ => 0, fun j hj f k => by rw [h j hj, Fin.add_zero]⟩

theorem rareAgreement : RareEdges EdgeCodec.state := by
  constructor <;> apply matchOfEq <;> decide +kernel

abbrev concrete (d : Slot → Fin 11) := classifier EdgeCodec.state d

theorem complete (d : Slot → Fin 11) : Checked (concrete d) :=
  covers EdgeCodec.checked EdgeCodec.small rareAgreement

/-- An arbitrary table of upper budgets is sufficient. The centre graph,
edge closure, exceptional representatives and their complete two-sided
compatibility test are independent of the table. -/
theorem reduce32 (d : Slot → Fin 11)
    (descent : Descent (concrete d))
    (base : ∀ j b s, legal s → canon (b,s) = target j → within s 23)
    (ten : ∀ q, (budget d q).val = 10 → q ∉ rareSlots →
      Fibre32 ((concrete d).rep q)) : upper 32 :=
  classifier32 EdgeCodec.checked EdgeCodec.small rareAgreement descent base ten

end Fto.Physical.ProductGraph
