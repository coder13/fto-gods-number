import Fto.StretchList

namespace Fto.Certified
open Sliced.Stretch

/-- The unmodified input predicates from both stages of the 32-turn project. -/
def catalogue (s : State) : Prop := row s ∨ Sliced.CensusPoints.representative s

theorem direct29 {s : State} (h : catalogue s) : within s 29 := by
  rcases h with (⟨b,hb,i,rfl⟩ | ⟨b,hb,i,rfl⟩) | ⟨b,hb,i,rfl⟩
  · exact allExtended b hb i
  · exact allRemaining b hb i
  · exact allCensusPoints b hb i

theorem images29 {s : State} (h : catalogue s) (a : Symmetry.Index) :
    within (Symmetry.act a s) 29 :=
  Symmetry.expand (labels (direct29 h)) (direct29 h) a

theorem solved29 {t : State} (h : covered t) : within t 29 := by
  obtain ⟨s,hs,a,rfl⟩ := h
  exact images29 (.inl hs) a

end Fto.Certified
