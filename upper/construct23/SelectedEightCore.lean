import LongHeadRunPlans
import Guard221Symmetry

/-! A variable physical core in an actual selected slice. The suffix is a
    transported, replayable receipt for slice 5. The core varies over all
    labelled zero-trit B actions. This gives a subfamily, not a slice cover. -/
namespace Fto.Construct23.SelectedEightCore
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.InterleavedProduct
open Fto.Construct23.IndependentPricedRuns (b_fixed centre_stable)
open Fto.Construct23.Guard221Symmetry
open Fto.Construct23.GuardSideCodec
open Fto.Construct23.ArrivalUnion

set_option maxHeartbeats 2000000

private theorem pair_id (s : State) :
    run s (([0,4] : List Shift).map bmove) = s := by
  have h : ∀ i : Site, src (bmove 0) (src (bmove 4) i) = i := by decide +kernel
  funext i
  exact congrArg s (h i)

private theorem triple_id (s : State) :
    run s (([0,0,0] : List Shift).map bmove) = s := by
  exact triple_step s (bmove 0)

private theorem double_inverse (s : State) (k : Shift) :
    run s (([k+4,k+4] : List Shift).map bmove) = step s (bmove k) := by
  have h : ∀ (k : Shift) (i : Site),
      src (bmove k) i = src (bmove (k+4)) (src (bmove (k+4)) i) := by
    decide +kernel
  funext i
  exact congrArg s (h k i).symm

private theorem filler (n : Nat) (hn : 2 ≤ n) :
    ∃ w : List Shift, w.length = n ∧ ∀ s : State, run s (w.map bmove) = s := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases h2 : n = 2
    · subst n; exact ⟨[0,4],rfl,pair_id⟩
    by_cases h3 : n = 3
    · subst n; exact ⟨[0,0,0],rfl,triple_id⟩
    obtain ⟨w,hw,he⟩ := ih (n-2) (by omega) (by omega)
    refine ⟨[0,4] ++ w,by simp [hw]; omega,?_⟩
    intro s
    rw [List.map_append,run_append,pair_id,he]

/-- Exact padding changes no physical action. A one-turn deficit uses the
    order-three generator identity, and larger deficits use null words. -/
theorem pad (w : List Shift) (hw : w.length ≤ 11) :
    ∃ v : List Shift, v.length = 11 ∧
      ∀ s : State, run s (v.map bmove) = run s (w.map bmove) := by
  by_cases h11 : w.length = 11
  · exact ⟨w,h11,fun _ => rfl⟩
  by_cases h10 : w.length = 10
  · cases w with
    | nil => simp at h10
    | cons k w =>
      refine ⟨(k+4) :: (k+4) :: w,by simp at *; omega,?_⟩
      intro s
      change run (run s (([k+4,k+4] : List Shift).map bmove)) (w.map bmove) =
        run (step s (bmove k)) (w.map bmove)
      rw [double_inverse]
  obtain ⟨v,hv,he⟩ := filler (11-w.length) (by omega)
  refine ⟨v ++ w,by simp [hv]; omega,?_⟩
  intro s
  rw [List.map_append,run_append,he]

noncomputable def core (c : Shell.Index) : List Shift :=
  Classical.choose (pad (FullBPhysical.wordAt c 0) (FullBPhysical.wordAt_spec c 0).1)

theorem core_spec (c : Shell.Index) :
    (core c).length = 11 ∧ ∀ s, run s ((core c).map bmove) =
      run s ((FullBPhysical.wordAt c 0).map bmove) :=
  Classical.choose_spec (pad (FullBPhysical.wordAt c 0) (FullBPhysical.wordAt_spec c 0).1)

def suffix (i : Fin 4) : List Move :=
  ([ [1,3,8,4,2,4,13], [10,12,1,15,5,15,2],
      [0,6,10,11,0,14,13], [1,7,13,15,8,6,5] ] : List (List Move)).getD i.val []

def selected (i : Fin 4) : Slice := ⟨false, fun j =>
  (([[39,39,40,43,42,40,43,42,39,43,42,40],
     [39,39,40,39,40,42,40,43,42,42,43,43],
     [39,39,40,39,43,42,43,42,43,40,40,42],
     [39,39,40,39,43,42,43,42,43,40,40,42]] : List (List Nat)).getD
      i.val []).getD j.val 0⟩

theorem seed_match (i : Fin 4) : sliceMatch (selected i) (run solved (suffix i)) := by
  have h : ∀ (i : Fin 4) (j : Fin 12), run solved (suffix i) (slot false j) =
      (selected i).colors j := by decide +kernel
  exact h i

noncomputable def state (i : Fin 4) (c : Shell.Index) :=
  run (run solved ((core c).map bmove)) (suffix i)

private theorem core_fixed (c : Shell.Index) :
    agree Projection.edge (run solved ((core c).map bmove)) solved ∧
    agree (Projection.centre true) (run solved ((core c).map bmove)) solved := by
  rw [(core_spec c).2]
  exact b_fixed _ (FullBPhysical.wordAt_spec c 0).2.2 _

theorem state_match (i : Fin 4) (c : Shell.Index) :
    sliceMatch (selected i) (state i c) := by
  have ht := agree_run centre_stable (core_fixed c).2 (suffix i)
  have hs : ∀ j : Fin 12, Projection.centre true (slot false j) := by decide +kernel
  intro j
  exact (ht _ (hs j)).trans (seed_match i j)

private theorem edge_image (i : Fin 4) (c : Shell.Index) :
    agree Projection.edge (state i c) (run solved (suffix i)) :=
  agree_run (fun m j h => (Fto.Projection.stable false m j).1 h)
    (core_fixed c).1 _

theorem state_injective (i : Fin 4) : Function.Injective (state i) := by
  have hw : Function.Injective (fun c : Shell.Index =>
      cWord (FullBPhysical.wordAt c 0)) := by
    intro a b h
    apply Fto.Construct23.FingerprintOrdering.key_injective
    change Fto.Construct23.FingerprintFinite.key (Shell.perm a) =
      Fto.Construct23.FingerprintFinite.key (Shell.perm b)
    rw [← (FullBPhysical.wordAt_spec a 0).2.1, ← (FullBPhysical.wordAt_spec b 0).2.1]
    exact congrArg Fto.Construct23.FingerprintFinite.key h
  have hi := PhysicalTipPairs.right_bshifts_injective solved
    (show legal solved from ⟨[],rfl⟩) (fun c => FullBPhysical.wordAt c 0) hw
  intro a b h
  apply hi
  apply TailImages.run_injective (suffix i)
  change run (run solved ((core a).map bmove)) (suffix i) =
    run (run solved ((core b).map bmove)) (suffix i) at h
  rwa [(core_spec a).2, (core_spec b).2] at h

private theorem seed_separated : ∀ i j : Fin 4,
    (∀ k : Site, Projection.edge k → run solved (suffix i) k = run solved (suffix j) k) →
      i = j := by decide +kernel

/-- The four families have distinct edge readings, even when their named
    centre slices coincide. No symmetry-orbit multiplier is asserted. -/
theorem families_injective : Function.Injective
    (fun z : Fin 4 × Shell.Index => state z.1 z.2) := by
  rintro ⟨i,a⟩ ⟨j,b⟩ h
  have he : i = j := seed_separated i j (fun k hk =>
    ((edge_image i a k hk).symm.trans (congrFun h k)).trans (edge_image j b k hk))
  subst j
  have hc : a = b := state_injective i (show state i a = state i b from h)
  subst b
  rfl

private theorem core_sides (w : List Shift) :
    ((w.map bmove).map (fun m => decide (onB m))) = List.replicate w.length true := by
  induction w with
  | nil => rfl
  | cons k w ih =>
    simp only [List.map_cons,List.length_cons,List.replicate_succ]
    rw [ih]
    simp [bmove_onB k]

/-- The emitted outward word has eight nonempty alternating runs, with
    actual head length 17 and final run length 1. Padding is charged. -/
theorem route_shape (i : Fin 4) (c : Shell.Index) :
    (((core c).map bmove ++ suffix i).map (fun m => decide (onB m))) =
      List.replicate 11 true ++ [false,true,false,true,false,true,false] := by
  have hs : ∀ i : Fin 4, (suffix i).map (fun m => decide (onB m)) =
      [false,true,false,true,false,true,false] := by decide +kernel
  rw [List.map_append,core_sides,(core_spec c).1,hs]

theorem state_bound (i : Fin 4) (c : Shell.Index) :
    legal (state i c) ∧ within (state i c) 18 := by
  let w := (core c).map bmove ++ suffix i
  have hw : w.length = 18 := by
    have hs : ∀ i : Fin 4, (suffix i).length = 7 := by decide +kernel
    simp [w,(core_spec c).1,hs]
  have he : run solved w = state i c := run_append _ _ _
  refine ⟨⟨w,he⟩,back w,?_,?_⟩
  · simpa only [back_length,hw] using (by decide : 18 ≤ 18)
  · rw [← he,ArrivalUnion.undo]
    exact solved_goal

#print axioms pad
#print axioms state_match
#print axioms families_injective
#print axioms route_shape
#print axioms state_bound
end Fto.Construct23.SelectedEightCore
