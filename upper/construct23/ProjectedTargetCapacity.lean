import ProjectedTarget
import AllSlicesCapacity
import ProjectedCapacity

/-! Capacity veto for arbitrary five-turn anchors, one full B segment, and
    the fixed projected access word. No actual giant inventory is evaluated. -/
namespace Fto.Construct23.ProjectedTargetCapacity
open Fto Fto.Construct23.ProjectedHead Fto.Construct23.ProjectedTarget
open Fto.Construct23.BOrbitForest Fto.Construct23.Guard221Symmetry
open Fto.Construct23.B03Predecessors
open Fto.Construct23.SymmetryLegalTransfer
open Fto.Construct23.ProjectedPalette Fto.Construct23.FullBPhysical

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000
noncomputable section
open scoped Classical

def words : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => [] :: (List.finRange 16).flatMap (fun m => (words n).map (m :: ·))

theorem words_complete (w : List Move) (n : Nat) (h : w.length ≤ n) : w ∈ words n := by
  induction n generalizing w with
  | zero =>
    have he : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [words]
  | succ n ih =>
    cases w with
    | nil => simp [words]
    | cons m w =>
      apply List.mem_cons_of_mem
      exact List.mem_flatMap.mpr ⟨m,List.mem_finRange _,List.mem_map.mpr
        ⟨w,ih w (by simp at h; omega),rfl⟩⟩

private theorem flat_constant {α β : Type} (xs : List α) (f : α → List β)
    (n : Nat) (h : ∀ x ∈ xs, (f x).length = n) :
    (xs.flatMap f).length = xs.length * n := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have hx := h x (by simp)
    have ht := ih (fun y hy => h y (by simp [hy]))
    simp only [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul]
    omega

def size : Nat → Nat
  | 0 => 1
  | n+1 => 1 + 16 * size n

theorem words_length (n : Nat) : (words n).length = size n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have h := flat_constant (List.finRange 16)
      (fun m => (words n).map (m :: ·)) (size n)
      (by intro m _; rw [List.length_map, ih])
    simp only [words, List.length_cons, size]
    rw [h, List.length_finRange]
    omega

def candidates : List State :=
  (words 5).flatMap (fun w => (BOrbitForest.inventory (run frame w)).map encode)

theorem candidates_length : candidates.length = 1043676990720 := by
  have h := flat_constant (words 5)
    (fun w => (BOrbitForest.inventory (run frame w)).map encode) 933120
    (by intro w _; rw [List.length_map, BOrbitForest.inventory_length])
  change ((words 5).flatMap _).length = _
  rw [h, words_length]
  decide +kernel

/-- Even allowing every five-turn anchor and a free choice of B action, this
    architecture cannot supply an inventory larger than the tuple bound. -/
theorem obstruction (xs : List State) (hn : xs.Nodup)
    (hi : ∀ t ∈ xs, legal t ∧ sliceMatch (nativeSlices 12) t)
    (large : 1043676990720 < xs.length) :
    ¬ (∀ t, legal t → sliceMatch (nativeSlices 12) t →
      ∃ w : List Move, w.length ≤ 5 ∧ radius (run frame w) (decode t) 11) := by
  intro supply
  have sub : xs ⊆ candidates := by
    intro t ht
    obtain ⟨hl,hm⟩ := hi t ht
    obtain ⟨w,hw,hr⟩ := supply t hl hm
    have hs : legal (run frame w) := legal_run (goal_legal ⟨3,rfl⟩) w
    obtain ⟨v,hv,_,he⟩ := hr
    have hit : decode t ∈ BOrbitForest.inventory (run frame w) :=
      (inventory_mem hs _).2 ⟨v,hv,he⟩
    exact List.mem_flatMap.mpr ⟨w,words_complete w 5 hw,
      List.mem_map.mpr ⟨decode t,hit,encode_decode hl⟩⟩
  have := hn.length_le_of_subset sub
  rw [candidates_length] at this
  omega

/-- Unconditional veto for the actual named slice, using its physical
    inventory. This does not rule out longer or differently ordered routes. -/
theorem no_full_slice : ¬ (∀ t, legal t → sliceMatch (nativeSlices 12) t →
    ∃ w : List Move, w.length ≤ 5 ∧ radius (run frame w) (decode t) 11) := by
  let t : Fto.Lower.LegalCoordinates.Position :=
    ⟨pointAt 0 (index 0), (cost_at 0 (index 0)).1⟩
  obtain ⟨xs,hn,hl,hi⟩ := AllSlicesCapacity.inventory (nativeSlices 12) t
    (selected_at 0 (index 0))
  exact obstruction xs hn hi (by rw [hl]; decide)

/-- A stronger veto uses normal forms for every anchor through ten turns.
    Even the full B radius is allowed independently of the anchor's cost. -/
theorem no_full_slice10 : ¬ (∀ t, legal t → sliceMatch (nativeSlices 12) t →
    ∃ w : List Move, w.length ≤ 10 ∧ radius (run frame w) (decode t) 11) := by
  let t : Fto.Lower.LegalCoordinates.Position :=
    ⟨pointAt 0 (index 0), (cost_at 0 (index 0)).1⟩
  obtain ⟨xs,hn,hl,hi⟩ := AllSlicesCapacity.inventory (nativeSlices 12) t
    (selected_at 0 (index 0))
  intro supply
  let pool := (ProjectedCapacity.words 10).flatMap
    (fun w => (BOrbitForest.inventory (run frame w)).map encode)
  have sub : xs ⊆ pool := by
    intro q hq
    obtain ⟨hq',hm⟩ := hi q hq
    obtain ⟨w,hw,v,hv,_,he⟩ := supply q hq' hm
    obtain ⟨u,hu,he',hn'⟩ := Fto.Lower.normalize frame w
    have hs : legal (run frame u) := legal_run (goal_legal ⟨3,rfl⟩) u
    have hit : decode q ∈ BOrbitForest.inventory (run frame u) := by
      apply (inventory_mem hs _).2
      exact ⟨v,hv,by rw [he']; exact he⟩
    exact List.mem_flatMap.mpr ⟨u,ProjectedCapacity.words_complete 10 u (by omega) hn',
      List.mem_map.mpr ⟨decode q,hit,encode_decode hq'⟩⟩
  have hle := hn.length_le_of_subset sub
  have hp := flat_constant (ProjectedCapacity.words 10)
    (fun w => (BOrbitForest.inventory (run frame w)).map encode) 933120
    (by intro w _; rw [List.length_map, BOrbitForest.inventory_length])
  have hb := ProjectedCapacity.words_bound 9
  change (ProjectedCapacity.words 10).length ≤ 1 + 16 * ProjectedCapacity.growth 9 at hb
  have hbound : (ProjectedCapacity.words 10).length * 933120 ≤ 332196066032037120 := by
    calc
      _ ≤ (1 + 16 * ProjectedCapacity.growth 9) * 933120 := Nat.mul_le_mul_right _ hb
      _ = _ := ProjectedCapacity.capacity_value
  change xs.length ≤ ((ProjectedCapacity.words 10).flatMap _).length at hle
  rw [hp, hl] at hle
  omega

#print axioms obstruction
#print axioms no_full_slice
#print axioms no_full_slice10

end
end Fto.Construct23.ProjectedTargetCapacity
