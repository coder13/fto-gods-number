import Fto.NonzeroCensus
import Fto.ShortPairList
import Fto.Tail23

namespace Fto.Physical.KeyBatch.ShortPaired
open Algebra Sliced Coverage

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

/-- Every shift of these short-ring keys is covered in at most 23 turns. -/
def reached : List Entry := ReturnUnion.reached ++ paired

theorem sublist : reached.Sublist Thirteen.reached :=
  (List.Sublist.refl ReturnUnion.reached).append subset

theorem unique : reached.Nodup := sublist.nodup Thirteen.throughThirteen

theorem reachedSize : reached.length = 2484990 := by
  rw [reached, List.length_append, ReturnUnion.reachedSize, pairedSize]

theorem solved : ∀ x ∈ reached, LongFamily.solves23 x := by
  intro x hx
  rcases List.mem_append.mp hx with h | h
  · exact fun a => weaken (ReturnUnion.listedShifts x h a) (by decide)
  exact pairedSolved x h

theorem census : ∃ xs : List Entry, xs.length = 2484990 ∧ xs.Nodup ∧
    ∀ x ∈ xs, shortKey x ∧ LongFamily.solves23 x :=
  ⟨reached,reachedSize,unique,fun x hx =>
    ⟨Thirteen.reachedShort (sublist.subset hx),solved x hx⟩⟩

theorem nonzero : ∃ xs : List Entry, xs.length = 4113044 ∧ xs.Nodup ∧
    ∀ x ∈ xs, (shortKey x ∨ NonzeroKeys.longKey x) ∧ LongFamily.solves23 x :=
  NonzeroCensus.join (b := 1628054) census
    ⟨NonzeroKeys.known, NonzeroKeys.size, NonzeroKeys.unique, NonzeroKeys.sound⟩

/-- At most 408671 primary keys still need the 32 exceptional shifts. -/
theorem tailBound (ys : List Entry) (nd : ys.Nodup)
    (pending : ∀ y ∈ ys, y ∈ Thirteen.pages.flatMap Page.entries ∧ y ∉ paired) :
    ys.length * Shell.tails.length ≤ 408671 * 32 := by
  have distinct : (ys ++ paired).Nodup := by
    refine List.nodup_append.mpr ⟨nd,(List.nodup_append.mp unique).2.1,?_⟩
    rintro x hx y hy rfl
    exact (pending x hx).2 hy
  have bound := distinct.length_le_of_subset (l₂ := Thirteen.pages.flatMap Page.entries) (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact (pending x h).1
    exact subset.subset h)
  rw [List.length_append, pairedSize, Thirteen.pageSize] at bound
  rw [Shell.tail_size]
  omega

def Tails : Prop :=
  ∀ p ∈ Thirteen.pages, ∀ i : Fin p.count, (p.ring,p.key i) ∉ paired →
    ∀ u ∈ Shell.tails, ∀ t, Multi.AtShift (Sparse.reference p i) u t → within t 23

def Remaining : Prop :=
  ∀ x : Entry, shortKey x → x ∉ Thirteen.reached → LongFamily.solves23 x

theorem close (tails : Tails) (rest : Remaining) :
    ∀ x : Entry, shortKey x → LongFamily.solves23 x := by
  intro x short
  by_cases done : x ∈ reached
  · exact solved x done
  by_cases listed : x ∈ Thirteen.reached
  · rcases List.mem_append.mp listed with h | h
    · exact False.elim (done (List.mem_append_left _ h))
    obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
    intro a
    apply Classical.byContradiction
    intro bad
    obtain ⟨u,hu,shift⟩ := Tail23.anyTail (List.all_eq_true.mp Thirteen.checked p hp) i a bad
    exact bad (tails p hp i (fun hx => done (List.mem_append_right _ hx)) u hu _ shift)
  exact rest x short listed

end Fto.Physical.KeyBatch.ShortPaired
