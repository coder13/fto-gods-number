import Fto.BaseCover
import Fto.WideList

namespace Fto.Fibre

def directBases := tiles ++ wide

theorem directCount : directBases.length = 50 := by
  rw [directBases,List.length_append,tileCount,wideCount]

theorem directChecked : directBases.all Tile.good = true := by
  simp [directBases,verified,wideChecked]

def inTable (s : State) := ∃ t ∈ directBases, t.state = s
def twenty (s : State) := ∃ t ∈ directBases, ∃ g : Symmetry.Index,
  sameBase s (Symmetry.act g t.state)

set_option maxHeartbeats 8000000 in
private theorem smallRows : ∀ t ∈ directBases, ∀ i, t.state i < 60 := by decide +kernel

/-- This table includes the original joint exceptions and all the new
    edge/centre classes. The implication has no route-count premise. -/
theorem directTwenty {s : State} (hs : legal s) (h : twenty s) : within s 32 := by
  obtain ⟨t,ht,g,hg⟩ := h
  have orbit : Orbit.From inTable (Symmetry.act g t.state) := by
    have lift {u : State} (hu : Orbit.From (· = t.state) u) : Orbit.From inTable u := by
      induction hu with
      | start he => exact .start ⟨t,ht,he.symm⟩
      | change k _ ih => exact .change k ih
    exact lift (Symmetry.generated (smallRows t ht) g)
  have small : ∀ b, inTable b → ∀ i, b i < 60 := by
    rintro _ ⟨q,hq,rfl⟩
    exact smallRows q hq
  apply reduce table small _ orbit hg hs
  rintro _ ⟨q,hq,rfl⟩ _ ⟨i,rfl⟩
  exact q.sound (List.all_eq_true.mp directChecked q hq) i

end Fto.Fibre
