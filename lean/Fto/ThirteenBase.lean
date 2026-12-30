import Fto.Thin9
import Fto.ReturnBase

namespace Fto.Physical.KeyBatch.Thirteen
open Algebra Sliced Coverage

variable {p : Page}

theorem anchor (ok : p.goodAt 13 = true) (i : Fin p.count) :
    within (Sparse.reference p i) 13 ∧
    ∃ v : Block, run (keyState p.ring (p.key i)) (turns v) = Sparse.reference p i := by
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at ok
  refine ⟨weaken (replayBound p.batch ok.2 i) ok.1,?_⟩
  rw [← p.beginAt]
  exact replayA i.isLt p.start p.pairs

theorem balance (ok : p.goodAt 13 = true) (i : Fin p.count) : balanced (p.key i) := by
  obtain ⟨⟨w,_,r,hr⟩,v,hv⟩ := anchor ok i
  have reach {s : State} (u : List Move) (fr : framed (run s u)) : framed s := by
    induction u generalizing s with
    | nil => exact fr
    | cons m u ih =>
      have h := framed_run (ih (s := step s m) fr) [inverse m]
      change framed (step (step s m) (inverse m)) at h
      rwa [undo_step] at h
  have fr : framed (run (keyState p.ring (p.key i)) (turns v)) := by
    rw [hv]
    exact reach w ⟨r,[],hr.symm⟩
  have bal := balancedB (reach _ fr)
  have recover : bColours (keyState p.ring (p.key i)) = p.key i := by
    funext j
    have read : ∀ j : Tip, let q := tipSite 2 j
        ¬q.val < 24 ∧ Projection.centre true q ∧
        Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48) = j := by decide +kernel
    simp only [bColours,Function.comp_apply,keyState,(read j).1,(read j).2.1,
      (read j).2.2,↓reduceIte]
  rwa [recover] at bal

theorem anyTail (ok : p.goodAt 13 = true) (i : Fin p.count) (a : Block)
    (bad : ¬ within (run (keyState p.ring (p.key i)) (turns a)) 22) :
    ∃ u ∈ Thin9.tails, Multi.AtShift (Sparse.reference p i) u
      (run (keyState p.ring (p.key i)) (turns a)) := by
  obtain ⟨small,v,hv⟩ := anchor ok i
  have h := Thin9.sparse _ small (back v ++ a)
  have align : run (Sparse.reference p i) ((back v ++ a).map move) =
      run (keyState p.ring (p.key i)) (turns a) := by
    rw [← hv,turns, List.map_append,run_append,run_back]
    rfl
  rw [align] at h
  exact h.resolve_right bad

open ReturnUnion

theorem shortEntries {ps : List Page}
    (ok : ps.all (fun p => p.goodAt 13) = true)
    (labels : ∀ p ∈ ps, Family.required .eleven p.ring = true)
    {x : Entry} (hx : x ∈ ps.flatMap Page.entries) : shortKey x := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp hx
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact ⟨labels p hp,balance (List.all_eq_true.mp ok p hp) i⟩

/-- Count keys still outside both lists, without requiring any tail proofs. -/
theorem exceptionBound (known : ∀ x ∈ reached, shortKey x) {ps : List Page}
    (ok : ps.all (fun p => p.goodAt 13) = true)
    (labels : ∀ p ∈ ps, Family.required .eleven p.ring = true)
    (unique : (reached ++ ps.flatMap Page.entries).Nodup)
    (ys : List Entry) (nd : ys.Nodup)
    (outside : ∀ y ∈ ys, shortKey y ∧ y ∉ reached ∧ y ∉ ps.flatMap Page.entries) :
    ys.length ≤ 2348802 - (ps.flatMap Page.entries).length := by
  have distinct : ((reached ++ ps.flatMap Page.entries) ++ ys).Nodup := by
    refine List.nodup_append.mpr ⟨unique,nd,?_⟩
    intro x hx y hy eq
    subst y
    exact (List.mem_append.mp hx).elim (outside x hy).2.1 (outside x hy).2.2
  have total := elevenBound _ distinct (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · rcases List.mem_append.mp h with h | h
      · exact known x h
      exact shortEntries ok labels h
    exact (outside x h).1)
  rw [List.length_append,List.length_append,reachedSize] at total
  omega

end Fto.Physical.KeyBatch.Thirteen
