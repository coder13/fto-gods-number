import Fto.ConcreteGraph
import Fto.SeedGraph

namespace Fto.Physical.ProductGraph
open Projection SingleSide

/-- A local certificate is sufficient for the entire shallow part.
No requirement on a successor of any of the 27 checked targets. -/
def Downhill (d : Slot → Fin 11) : Prop :=
  ∀ q, (budget d q).val ≤ 9 → q ∉ SeedGraph.slots →
    ∃ m r, canon (false,step ((concrete d).rep q) m) = (concrete d).atSlot r ∧
      (budget d r).val < (budget d q).val

theorem descend {d} (next : Downhill d) : Descent (concrete d) := by
  intro q low
  by_cases h : q ∈ SeedGraph.slots
  · exact Or.inl (SeedGraph.hit q h)
  · exact Or.inr (next q low h)

theorem downhill32 (d : Slot → Fin 11) (next : Downhill d)
    (base : ∀ j b s, legal s → canon (b,s) = target j → within s 23)
    (ten : ∀ q, (budget d q).val = 10 → q ∉ rareSlots →
      Fibre32 ((concrete d).rep q)) : upper 32 :=
  reduce32 d (descend next) base ten

end Fto.Physical.ProductGraph
