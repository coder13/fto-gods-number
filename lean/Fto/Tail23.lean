import Fto.ThirteenClosure
import Fto.DuoCensus
import Fto.LongFamily

namespace Fto.Physical.KeyBatch.Tail23
open Algebra Sliced Coverage

/-- Ten further turns suffice except at the 32 relative shifts in Shell.tails. -/
theorem anyTail {p : Page} (ok : p.goodAt 13 = true) (i : Fin p.count) (a : Block)
    (bad : ¬ within (run (keyState p.ring (p.key i)) (turns a)) 23) :
    ∃ u ∈ Shell.tails, Multi.AtShift (Sparse.reference p i) u
      (run (keyState p.ring (p.key i)) (turns a)) := by
  obtain ⟨small,v,hv⟩ := Thirteen.anchor ok i
  have align : run (Sparse.reference p i) (turns (back v ++ a)) =
      run (keyState p.ring (p.key i)) (turns a) := by
    rw [← hv,turns,turns,List.map_append,run_append,run_back]
    rfl
  rcases Shell.sparse HA.valid (back v ++ a) with ⟨u,hu,hc,he⟩ | h
  · exact ⟨u,hu,align ▸ Multi.realizes _ u (back v ++ a) hc he⟩
  · apply False.elim
    apply bad
    rw [← align]
    exact Shell.via _ small _ h

def Tails (extra : List Entry) : Prop :=
  ∀ p ∈ Thirteen.pages, ∀ i : Fin p.count,
    (p.ring,p.key i) ∉ DuoCensus.reached → (p.ring,p.key i) ∉ extra →
    ∀ u ∈ Shell.tails, ∀ t, Multi.AtShift (Sparse.reference p i) u t → within t 23

def Remaining (extra : List Entry) : Prop :=
  ∀ x : Entry, shortKey x → x ∉ Thirteen.reached → x ∉ extra → LongFamily.solves23 x

theorem close (extra : List Entry) (doneExtra : ∀ x ∈ extra, LongFamily.solves23 x)
    (tails : Tails extra) (rest : Remaining extra) :
    ∀ x : Entry, shortKey x → LongFamily.solves23 x := by
  intro x short
  by_cases hx : x ∈ extra
  · exact doneExtra x hx
  by_cases hd : x ∈ DuoCensus.reached
  · exact fun a => weaken (DuoCensus.listedShifts NineRoutes.checked hd a) (by decide)
  by_cases ht : x ∈ Thirteen.reached
  · rcases List.mem_append.mp ht with h | h
    · exact False.elim (hd (List.mem_append_left _ h))
    obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
    intro a
    apply Classical.byContradiction
    intro bad
    obtain ⟨u,hu,shift⟩ := anyTail (List.all_eq_true.mp Thirteen.checked p hp) i a bad
    exact bad (tails p hp i hd hx u hu _ shift)
  exact rest x short ht hx

end Fto.Physical.KeyBatch.Tail23
