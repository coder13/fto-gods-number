import Fto.NonzeroKeys
import Fto.Tail23

namespace Fto.Physical.KeyBatch.LongTail
open Algebra Sliced Coverage NonzeroKeys

def reached (ps : List Page) := known ++ ps.flatMap Page.entries

/-- Only the unpaired anchors need the exceptional shifts. -/
def Tails (ps : List Page) (paired : List Entry) : Prop :=
  ∀ p ∈ ps, ∀ i : Fin p.count, (p.ring,p.key i) ∉ paired →
    ∀ u ∈ Shell.tails, ∀ t, Multi.AtShift (Sparse.reference p i) u t → within t 23

def Remaining (ps : List Page) : Prop :=
  ∀ x : Entry, longKey x → x ∉ reached ps → LongFamily.solves23 x

variable {ps : List Page} {paired : List Entry}

theorem remainingBound (ok : ps.all (fun p => p.goodAt 13) = true)
    (labels : ∀ p ∈ ps, Family.required .fifteen p.ring = true)
    (unique : (known ++ ps.flatMap Page.entries).Nodup)
    (ys : List Entry) (nd : ys.Nodup)
    (outside : ∀ y ∈ ys, longKey y ∧ y ∉ reached ps) :
    ys.length ≤ 3915946 - (ps.flatMap Page.entries).length := by
  obtain ⟨_,fresh,sep⟩ := List.nodup_append.mp unique
  have distinct : (ps.flatMap Page.entries ++ ys).Nodup := by
    refine List.nodup_append.mpr ⟨fresh,nd,?_⟩
    rintro x hx y hy rfl
    exact (outside x hy).2 (List.mem_append_right _ hx)
  have bound := NonzeroKeys.outside _ distinct (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · refine ⟨?_,fun hk => sep x hk x h rfl⟩
      obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
      obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
      exact ⟨labels p hp,Thirteen.balance (List.all_eq_true.mp ok p hp) i⟩
    exact ⟨(outside x h).1,fun hk => (outside x h).2 (List.mem_append_left _ hk)⟩)
  rw [List.length_append] at bound
  omega

theorem tailBound (unique : (known ++ ps.flatMap Page.entries).Nodup)
    (sub : paired.Sublist (ps.flatMap Page.entries)) (ys : List Entry) (nd : ys.Nodup)
    (pending : ∀ y ∈ ys, y ∈ ps.flatMap Page.entries ∧ y ∉ paired) :
    ys.length * Shell.tails.length ≤ ((ps.flatMap Page.entries).length - paired.length) * 32 := by
  have distinct : (ys ++ paired).Nodup := by
    refine List.nodup_append.mpr ⟨nd,sub.nodup (List.nodup_append.mp unique).2.1,?_⟩
    rintro x hx y hy rfl
    exact (pending x hx).2 hy
  have bound := distinct.length_le_of_subset (l₂ := ps.flatMap Page.entries) (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact (pending x h).1
    exact sub.subset h)
  rw [List.length_append] at bound
  rw [Shell.tail_size]
  omega

theorem reduce (ok : ps.all (fun p => p.goodAt 13) = true)
    (solved : ∀ x ∈ paired, LongFamily.solves23 x)
    (tails : Tails ps paired) (rest : Remaining ps) : NonzeroKeys.Remaining := by
  intro x hx hk
  by_cases done : x ∈ paired
  · exact solved x done
  by_cases listed : x ∈ ps.flatMap Page.entries
  · obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp listed
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
    intro a
    apply Classical.byContradiction
    intro bad
    obtain ⟨u,hu,shift⟩ := Tail23.anyTail (List.all_eq_true.mp ok p hp) i a bad
    exact bad (tails p hp i done u hu _ shift)
  exact rest x hx (fun h => (List.mem_append.mp h).elim hk listed)

theorem close (ok : ps.all (fun p => p.goodAt 13) = true)
    (solved : ∀ x ∈ paired, LongFamily.solves23 x)
    (tails : Tails ps paired) (rest : Remaining ps) :
    ∀ x : Entry, longKey x → LongFamily.solves23 x :=
  NonzeroKeys.close (reduce ok solved tails rest)

end Fto.Physical.KeyBatch.LongTail
