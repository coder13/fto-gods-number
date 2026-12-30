import Fto.LongTail
import Fto.Finish26

namespace Fto.Physical.KeyBatch.NonzeroCensus
open NonzeroKeys Coverage

/-- The two ranges use disjoint ring IDs, even when their centre colours agree. -/
theorem join {a b : Nat}
    (left : ∃ xs : List Entry, xs.length = a ∧ xs.Nodup ∧
      ∀ x ∈ xs, shortKey x ∧ LongFamily.solves23 x)
    (right : ∃ xs : List Entry, xs.length = b ∧ xs.Nodup ∧
      ∀ x ∈ xs, longKey x ∧ LongFamily.solves23 x) :
    ∃ xs : List Entry, xs.length = a+b ∧ xs.Nodup ∧
      ∀ x ∈ xs, (shortKey x ∨ longKey x) ∧ LongFamily.solves23 x := by
  obtain ⟨u,hu,nu,su⟩ := left
  obtain ⟨v,hv,nv,sv⟩ := right
  refine ⟨u ++ v, by rw [List.length_append,hu,hv], List.nodup_append.mpr ⟨nu,nv,?_⟩,?_⟩
  · rintro x hx _ hy rfl
    have lo := (su x hx).1.1
    have hi := (sv x hy).1.1
    simp only [Family.required,decide_eq_true_eq] at lo hi
    omega
  · intro x hx
    rcases List.mem_append.mp hx with h|h
    · exact ⟨Or.inl (su x h).1,(su x h).2⟩
    exact ⟨Or.inr (sv x h).1,(sv x h).2⟩

theorem long {pages : List Page} {paired : List Entry} {n : Nat}
    (ok : pages.all (fun p => p.goodAt 13) = true)
    (labels : ∀ p ∈ pages, Family.required .fifteen p.ring = true)
    (nd : (known ++ pages.flatMap Page.entries).Nodup)
    (sub : paired.Sublist (pages.flatMap Page.entries))
    (solved : ∀ x ∈ paired, LongFamily.solves23 x) (len : paired.length = n) :
    ∃ xs : List Entry, xs.length = 1628054+n ∧ xs.Nodup ∧
      ∀ x ∈ xs, longKey x ∧ LongFamily.solves23 x := by
  refine ⟨known ++ paired, by rw [List.length_append,NonzeroKeys.size,len],
    (sub.append_left known).nodup nd, ?_⟩
  intro x hx
  rcases List.mem_append.mp hx with h | h
  · exact NonzeroKeys.sound x h
  refine ⟨?_,solved x h⟩
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp (sub.subset h)
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact ⟨labels p hp,Thirteen.balance (List.all_eq_true.mp ok p hp) i⟩

end Fto.Physical.KeyBatch.NonzeroCensus
