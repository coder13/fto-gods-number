import Fto.FamilyCertificate
import Fto.Lower.FamilyRewrite

namespace Fto.Lower.FamilyBall
open Fibre FamilyRewrite

/-- For any route policy, even when several anchors can supply each row,
at least one of k+1 test rows is present if at most k rows are missing. -/
theorem gate {α : Type} (covered : α → Bool) (all sample : List α)
    (sub : sample.Sublist all) (k : Nat) (large : k < sample.length)
    (few : (all.filter (fun x => !covered x)).length ≤ k) :
    ∃ x ∈ sample, covered x = true := by
  apply Classical.byContradiction
  intro h
  have e : sample.filter (fun x => !covered x) = sample := by
    apply List.filter_eq_self.mpr
    intro a ha
    cases he : covered a
    · rfl
    · exact False.elim (h ⟨a,ha,he⟩)
  have bound := (List.Sublist.filter (fun x => !covered x) sub).length_le
  rw [e] at bound
  exact Nat.not_le_of_gt large (Nat.le_trans bound few)

private theorem transport (s : State) (i : Fin 11520) (q : List Move) :
    ∃ j, sameCorners (run (join s (corner i)) q) (corner j) := by
  induction q generalizing s i with
  | nil =>
    exact ⟨i,fun a ha => by simp [run,join,ha]⟩
  | cons m rest ih =>
    obtain ⟨_,⟨j,rfl⟩,hj⟩ := table.closed (corner i) ⟨i,rfl⟩ m
    let t := step (join s (corner i)) m
    have h : t = join t (corner j) := by
      funext a
      unfold join
      split
      · rename_i ha
        have move : ∀ m (a : Site), a.val < 24 → (src m a).val < 24 := by decide +kernel
        exact Eq.trans (show t a = step (corner i) m a by
          simp [t,step,join,move m a ha]) (hj a ha)
      · rfl
    change ∃ k, sameCorners (run t rest) (corner k)
    rw [h]
    exact ih t j

/-- Row indices are taken at the root. Each can use its own anchor and its
own short route from the target to the anchor. No optimality is required. -/
theorem cover (base : State) (q : List Move) (bound : ∀ p, run base q p < 60)
    (routes : ∀ i : Fin 11520, ∃ (a u : List Move) (n : Nat),
      run (run (join base (corner i)) q) u = run (join base (corner i)) a ∧
      within (run (join base (corner i)) a) n ∧ u.length + n ≤ 23)
    {s : State} (hs : legal s) (hb : sameBase s (run base q)) :
    within s 23 := by
  apply FamilyCertificate.family (run base q) bound _ hs hb
  intro i
  let t := join (run base q) (corner i)
  obtain ⟨j,hj⟩ := transport (run base q) i (back q)
  have hbase : sameBase t (run base q) := by
    intro a ha
    simp [t,join,Nat.not_lt_of_ge ha]
  have h := preserve hbase (back q)
  rw [cancel] at h
  have root : run t (back q) = join base (corner j) := by
    funext a
    unfold join
    split
    · exact hj a ‹_›
    · exact h a (by omega)
  obtain ⟨a,u,n,hit,answer,budget⟩ := routes j
  rw [← root,restore] at hit
  exact prepend (u:=u) (by rw [hit,root]; exact answer) budget

#print axioms gate
#print axioms cover
end Fto.Lower.FamilyBall
