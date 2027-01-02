import Fto.Model

/-! A projection screen can rule out membership in a specified ordered
product. It cannot rule out short solutions outside that product. -/
namespace Fto.Construct23.EntranceObstruction
open Fto

def EdgeEq (s t : State) : Prop :=
  ∀ i : Site, 24 ≤ i.val → i.val < 36 → s i = t i

theorem src_edge : ∀ m : Move, ∀ i : Site,
    24 ≤ i.val → i.val < 36 → 24 ≤ (src m i).val ∧ (src m i).val < 36 := by
  decide +kernel

theorem edge_run {s t : State} (h : EdgeEq s t) (w : List Move) :
    EdgeEq (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    exact ih (fun i lo hi => h (src m i) (src_edge m i lo hi).1 (src_edge m i lo hi).2)

theorem entrance_projection {k v u : List Move}
    (hk : EdgeEq (run solved k) solved)
    (hv : EdgeEq (run solved v) solved) :
    EdgeEq (run (run (run solved k) v) u) (run solved u) := by
  have h : EdgeEq (run (run solved k) v) solved := by
    intro i lo hi
    exact (edge_run hk v i lo hi).trans (hv i lo hi)
  exact edge_run h u

/-- This excludes only entrances of the specified form and cost. -/
theorem excludes_product {s : State} {d : Nat}
    (miss : ∀ u : List Move, u.length ≤ d → ¬ EdgeEq s (run solved u)) :
    ¬ ∃ k v u : List Move, u.length ≤ d ∧
      EdgeEq (run solved k) solved ∧ EdgeEq (run solved v) solved ∧
      s = run (run (run solved k) v) u := by
  rintro ⟨k, v, u, hu, hk, hv, rfl⟩
  exact miss u hu (entrance_projection hk hv)

#print axioms excludes_product

def back : List Move → List Move
  | [] => []
  | m :: w => back w ++ [inverse m]

theorem back_length (w : List Move) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back, List.length_append, ih]

theorem undo_run (s : State) (w : List Move) : run (run s w) (back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (run (step s m) w) (back w ++ [inverse m]) = s
    rw [run_append, ih]
    exact undo_step s m

theorem solved_goal : goal solved := by
  have h : ∀ i : Site, Fin.ofNat 60 (readSite (frameRow 0) i) = i :=
    by decide +kernel
  exact ⟨0, funext fun i => (congrArg solved (h i)).symm⟩

def atomWords : List (List Move) := [[0, 3, 0, 2, 8, 11, 0, 10, 0], [0, 4, 0, 5, 8, 12, 0, 13, 0], [0, 6, 0, 1, 8, 14, 0, 9, 0], [1, 4, 1, 5, 9, 12, 1, 13, 1], [3, 0, 3, 7, 11, 8, 3, 15, 3], [3, 1, 3, 6, 11, 9, 3, 14, 3], [3, 5, 3, 4, 11, 13, 3, 12, 3], [4, 1, 4, 6, 12, 9, 4, 14, 4], [8, 1, 8, 6, 0, 9, 8, 14, 8], [8, 2, 8, 3, 0, 10, 8, 11, 8], [8, 5, 8, 4, 0, 13, 8, 12, 8], [9, 5, 9, 4, 1, 13, 9, 12, 9], [11, 4, 11, 5, 3, 12, 11, 13, 11], [11, 6, 11, 1, 3, 14, 11, 9, 11], [11, 7, 11, 0, 3, 15, 11, 8, 11], [12, 6, 12, 1, 4, 14, 12, 9, 12]]

def atom (i : Fin 16) : List Move := atomWords.getD i.val []

theorem atom_len : ∀ i : Fin 16, (atom i).length = 9 := by decide +kernel

theorem atom_edge : ∀ i : Fin 16, EdgeEq (run solved (atom i)) solved := by
  unfold EdgeEq
  decide +kernel

/-- Ten turns for an arbitrary entrance, four for an edge-fixing
    middle word, and nine for one of the certified corner loops. -/
theorem ten_four_nine (u v : List Move) (hu : u.length ≤ 10)
    (hv : v.length ≤ 4) (i : Fin 16) :
    within (run (run (run solved (atom i)) v) u) 23 := by
  refine ⟨back u ++ back v ++ back (atom i), ?_, ?_⟩
  · simp only [List.length_append, back_length]
    have h : (atom i).length = 9 := atom_len i
    omega
  · simp only [run_append, undo_run]
    exact solved_goal

#print axioms ten_four_nine


def BodyEq (s t : State) : Prop := ∀ i : Site, 24 ≤ i.val → s i = t i

theorem body_run {s t : State} (h : BodyEq s t) (w : List Move) :
    BodyEq (run s w) (run t w) := by
  have srcBody : ∀ m : Move, ∀ i : Site, 24 ≤ i.val → 24 ≤ (src m i).val :=
    by decide +kernel
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih => exact ih (fun i hi => h (src m i) (srcBody m i hi))

theorem run_injective (w : List Move) :
    Function.Injective (fun s : State => run s w) := by
  intro s t h
  have e := congrArg (fun z => run z (back w)) h
  simpa only [undo_run] using e

/-- Reversing the two inner factors is sound when the correction preserves
    the body of the particular middle state. Solved-body preservation alone
    is insufficient for this ordering. -/
theorem reordered_covered (k v u : List Move)
    (cost : v.length + k.length + u.length ≤ 23) :
    within (run (run (run solved v) k) u) 23 := by
  refine ⟨back u ++ back k ++ back v, ?_, ?_⟩
  · simp only [List.length_append, back_length]
    omega
  · simp only [run_append, undo_run]
    exact solved_goal

theorem reordered_separate {I J L : Type}
    (u : I → List Move) (v : J → List Move) (k : I → J → L → List Move)
    (pres : ∀ i j l, BodyEq (run (run solved (v j)) (k i j l)) (run solved (v j)))
    (middle : ∀ j, EdgeEq (run solved (v j)) solved)
    (edgeSep : ∀ i i', EdgeEq (run solved (u i)) (run solved (u i')) → i = i')
    (bodySep : ∀ j j', BodyEq (run solved (v j)) (run solved (v j')) → j = j')
    (innerSep : ∀ i j, Function.Injective (fun l => run (run solved (v j)) (k i j l)))
    {i i' : I} {j j' : J} {l l' : L}
    (h : run (run (run solved (v j)) (k i j l)) (u i) =
         run (run (run solved (v j')) (k i' j' l')) (u i')) :
    i = i' ∧ j = j' ∧ l = l' := by
  have proj (a : I) (b : J) (c : L) :
      EdgeEq (run (run solved (v b)) (k a b c)) solved := by
    intro q lo hi
    exact (pres a b c q lo).trans (middle b q lo hi)
  have ei : i = i' := edgeSep _ _ (by
    intro q lo hi
    have a := edge_run (proj i j l) (u i) q lo hi
    have b := edge_run (proj i' j' l') (u i') q lo hi
    exact a.symm.trans ((congrArg (fun s : State => s q) h).trans b))
  subst i'
  have e := run_injective (u i) h
  have ej : j = j' := bodySep _ _ (by
    intro q lo
    exact (pres i j l q lo).symm.trans
      ((congrArg (fun s : State => s q) e).trans (pres i j' l' q lo)))
  subst j'
  exact ⟨rfl, rfl, innerSep i j e⟩

#print axioms reordered_covered
#print axioms reordered_separate
end Fto.Construct23.EntranceObstruction
