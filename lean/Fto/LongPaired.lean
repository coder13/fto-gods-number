import Fto.Second23
import Fto.MarkedCount

namespace Fto.Physical.KeyBatch.LongPaired
open Algebra Sliced Coverage TwoAnchor

def diff (t : Duo) (f : Tip → Tip) : Nat :=
  Second23.difference t.main.count (Second23.action t.main.count t.main.pairs)
    (Second23.action t.main.count t.pairs) f (List.finRange 12)

/-- Retain lanes where neither corner alignment agrees. -/
def marker (t : Duo) : Nat := diff t id &&& diff t Algebra.flip

private theorem separate (t : Duo) (i : Fin t.main.count) (f : Tip → Tip)
    (h : byte (diff t f) i.val ≠ 0) :
    cWord (word i.val t.main.pairs) ≠ cWord (word i.val t.pairs) ∘ f := by
  intro eq
  apply h
  apply Second23.equalByte i.isLt
  intro j
  rw [Second23.read i.isLt, Second23.read i.isLt, eq]
  rfl

theorem sound (t : Duo) (hm : t.main.goodAt 13 = true) (ha : t.alt.goodAt 13 = true)
    (i : Fin t.main.count) (h : byte (marker t) i.val ≠ 0) :
    LongFamily.solves23 (t.main.entry i.val) := by
  rw [marker, byte_and] at h
  intro w
  refine Algebra.twoWitnesses HA.short _ _ _ (n := 13) ?_
    (TwoAnchor.anchored t.main hm i) (TwoAnchor.anchored t.alt ha i) w
  rintro (e|e)
  · exact separate t i id (by intro z; simp [z] at h) e
  · apply separate t i Algebra.flip (by intro z; simp [z] at h)
    funext j
    rw [e]
    exact (c_flip _ _).symm

def selected (t : Duo) : List Entry :=
  ((List.finRange t.main.count).filter (fun i => byte (marker t) i.val != 0)).map
    (fun i => t.main.entry i.val)

def count (t : Duo) : Nat :=
  Sparse.markedBytes ⟨t.main, 0, [], marker t⟩

theorem selected_length (t : Duo) : (selected t).length = count t := by
  rw [selected,List.length_map]
  exact Sparse.markedBytesEq ⟨t.main, 0, [], marker t⟩

theorem selected_sublist (t : Duo) : (selected t).Sublist t.main.entries :=
  List.filter_sublist.map _

theorem selected_covered (t : Duo) (hm : t.main.goodAt 13 = true)
    (ha : t.alt.goodAt 13 = true) : ∀ x ∈ selected t, LongFamily.solves23 x := by
  intro x hx
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
  exact sound t hm ha i (by simpa using (List.mem_filter.mp hi).2)

def entries (ts : List Duo) := ts.flatMap selected

theorem length (ts : List Duo) : (entries ts).length = (ts.map count).sum := by
  simp only [entries,List.length_flatMap,selected_length]

theorem sublist (ts : List Duo) :
    (entries ts).Sublist ((ts.map Duo.main).flatMap Page.entries) := by
  induction ts with
  | nil => exact List.Sublist.refl []
  | cons t ts ih => exact (selected_sublist t).append ih

theorem covered (ts : List Duo)
    (ok : ∀ t ∈ ts, t.main.goodAt 13 = true ∧ t.alt.goodAt 13 = true) :
    ∀ x ∈ entries ts, LongFamily.solves23 x := by
  intro x hx
  obtain ⟨t,ht,hx⟩ := List.mem_flatMap.mp hx
  exact selected_covered t (ok t ht).1 (ok t ht).2 x hx

end Fto.Physical.KeyBatch.LongPaired
