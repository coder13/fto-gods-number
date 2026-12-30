import Fto.KeyBound
import Fto.CompletedKeys

namespace Fto.Physical.KeyBatch
open Coverage Algebra

def shortKey (x : Entry) := Family.required .eleven x.1 = true ∧ balanced x.2
def solves (x : Entry) := ∀ a : Block, within (run (keyState x.1 x.2) (turns a)) 22

/-- Bound an arbitrary duplicate-free list of exceptions by adjoining it
to a disjoint list of solved keys. Neither list needs to be exhaustive. -/
theorem remainderBound {n : Nat} (cert : ∃ xs : List Entry, xs.length = n ∧ xs.Nodup ∧
    ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧ solves x)
    (ys : List Entry) (nd : ys.Nodup) (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) :
    ys.length ≤ 4065600 - n := by
  obtain ⟨xs,len,unique,ok⟩ := cert
  have disjoint : (xs ++ ys).Nodup := by
    refine List.nodup_append.mpr ⟨unique,nd,?_⟩
    intro x hx y hy eq
    subst y
    exact (bad x hy).2 (ok x hx).2.2
  have total := elevenBound _ disjoint (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact ⟨(ok x h).1,(ok x h).2.1⟩
    exact (bad x h).1)
  rw [List.length_append,len] at total
  omega

theorem Union.exceptionBound (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 2881816 :=
  remainderBound (n := 1183784) Union.census ys nd bad

end Fto.Physical.KeyBatch
