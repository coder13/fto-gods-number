import ProjectedHead

/-! A capacity bound for the fixed-selector priced-head family, using a
    coarsened center projection. The numerical walk count is an importable
    premise, independently calculated by the native dynamic program. -/
namespace Fto.Construct23.ProjectedCoarseCapacity
open Fto Fto.Construct23.ProjectedHead
open Fto.Construct23.ArrivalUnion Fto.Construct23.GuardSideCodec
open Fto.Construct23.BOrbitForest

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

private def spellings : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => [] :: ((List.finRange 16).flatMap fun m =>
      (spellings n).map (m :: ·))

private theorem spellings_complete (n : Nat) (w : List Move) (h : w.length ≤ n) :
    w ∈ spellings n := by
  induction n generalizing w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [spellings]
  | succ n ih =>
    cases w with
    | nil => simp [spellings]
    | cons m w =>
      exact List.mem_cons_of_mem _ (List.mem_flatMap.mpr
        ⟨m,List.mem_finRange _,List.mem_map.mpr
          ⟨w,ih w (by simp at h; omega),rfl⟩⟩)

def coarse (f : Nat → Bool) (w : List Move) : Prop :=
  ∀ i : Fin 12, f (run frame (back w) (slot false i)) = f (rawPalette i)

noncomputable def coarseWords (f : Nat → Bool) : List (List Move) := by
  classical
  exact (spellings 10).filter (fun w => decide (coarse f w))

private theorem flat_bound {α β : Type} (xs : List α) (f : α → List β) (k : Nat)
    (h : ∀ x ∈ xs, (f x).length ≤ k) : (xs.flatMap f).length ≤ xs.length * k := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have hx := h x (by simp)
    have ht := ih (fun y hy => h y (by simp [hy]))
    simp only [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul]
    omega

/-- The only numerical premise is the count of projected words. It is
    deliberately separate from the physical word and inventory proofs. -/
theorem capacity (f : Nat → Bool) (n : Nat)
    (count : (coarseWords f).length ≤ n) (xs : List State) (nd : xs.Nodup)
    (covered : ∀ t ∈ xs, ∃ w : List Move, w.length ≤ 10 ∧ fits w ∧
      ∃ z : Shell.Index × Fto.Algebra.Edge, point w z = t) :
    xs.length ≤ n * 933120 := by
  classical
  let pool := (coarseWords f).flatMap ProjectedHead.inventory
  have sub : xs ⊆ pool := by
    intro t ht
    obtain ⟨w,hw,hf,z,hz⟩ := covered t ht
    apply List.mem_flatMap.mpr
    refine ⟨w, ?_, ?_⟩
    · unfold coarseWords
      apply List.mem_filter.mpr
      exact ⟨spellings_complete 10 w hw, decide_eq_true (fits_coarsened f w hf)⟩
    · obtain ⟨i,hi⟩ := BOrbitForest.index_surj z
      apply List.mem_map.mpr
      exact ⟨i,List.mem_finRange _,by rw [hi]; exact hz⟩
  have hlen := nd.length_le_of_subset sub
  have hp := flat_bound (coarseWords f) ProjectedHead.inventory 933120
    (by intro w _; exact Nat.le_of_eq (ProjectedHead.inventory_length w))
  change xs.length ≤ ((coarseWords f).flatMap ProjectedHead.inventory).length at hlen
  exact Nat.le_trans hlen (Nat.le_trans hp (Nat.mul_le_mul_right _ count))

#print axioms capacity
end Fto.Construct23.ProjectedCoarseCapacity
