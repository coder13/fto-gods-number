import Fto.TighterList

namespace Fto.Certified
open Sliced.Tighter

/-- The source predicate is exactly the one used for the earlier 32-turn proof. -/
theorem direct31 (s : State) (h : row s) : within s 31 := by
  rcases h with ⟨b,hb,i,rfl⟩ | ⟨b,hb,i,rfl⟩
  · exact allExtended b hb i
  · exact allRemaining b hb i

theorem solved31 {t : State} (h : covered t) : within t 31 := by
  obtain ⟨s,hs,a,rfl⟩ := h
  have hit := direct31 s hs
  exact Symmetry.expand (labels hit) hit a

end Fto.Certified
