import PricedScheduleSupply

/-! Whole-slice reach for the selected-prefix, common-trit A-tail architecture.
    The criterion is sufficient. Its four-turn instance is too small to satisfy
    the common-trit supply premise. -/
namespace Fto.Construct23.WholeScheduleCriterion
open Fto Fto.Algebra Fto.Construct23.AlternatingKernel
open Fto.Construct23.PricedScheduleSupply
open Fto.Construct23.Guard221Symmetry Fto.Construct23.NamedSlicePortfolio

theorem whole_slice (bs : List Bool) (k : Nat) (deny : List Nat)
    (p : Slice) (t : Fto.Lower.LegalCoordinates.Position)
    (ht : sliceMatch p t.val)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (i : Index bs k deny) (r : Edge),
        ∀ c : Shell.Index, Fto.Fibre.sameBase (point (head bs k deny) (i,c,r))
          (bodyAt (fiber p t q) e)) :
    ∀ s, legal s → sliceMatch p s → within s (k+11) := by
  apply AlternatingKernel.whole_slice (head bs k deny) p t ht (k+11)
  intro q e
  obtain ⟨i,r,hr⟩ := supply q e
  exact ⟨i,r,by have := head_cost bs k deny i; omega,hr⟩

private def allWords : Nat → List (List Move)
  | 0 => [[]]
  | k+1 => [] :: (allWords k).flatMap (fun w => (List.finRange 16).map (· :: w))

private theorem all_length (k : Nat) : (allWords (k+1)).length =
    1 + (allWords k).length * 16 := by
  have aux (ws : List (List Move)) :
      (ws.flatMap (fun w => (List.finRange 16).map (· :: w))).length = ws.length * 16 := by
    induction ws with
    | nil => rfl
    | cons w ws ih =>
      simp only [List.flatMap_cons, List.length_append, List.length_map,
        List.length_finRange, List.length_cons, ih]
      omega
  change ( _ :: _).length = _
  rw [List.length_cons,aux]
  omega

private theorem all_mem (k : Nat) (w : List Move) (h : w.length ≤ k) :
    w ∈ allWords k := by
  induction k generalizing w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [allWords]
  | succ k ih =>
    cases w with
    | nil => simp [allWords]
    | cons m w =>
      have hw : w.length ≤ k := by simp only [List.length_cons] at h; omega
      apply List.mem_cons.mpr
      right
      exact List.mem_flatMap.mpr ⟨w,ih w hw,
        List.mem_map.mpr ⟨m,List.mem_finRange m,rfl⟩⟩

private theorem length_four : (allWords 4).length = 69905 := by
  rw [all_length,all_length,all_length,all_length]
  rfl

/-- This veto concerns a common prefix and trit per body, with a full A
    tail. It does not rule out varying the prefix or trit per corner. -/
theorem no_four_turn_supply (bs : List Bool) (deny : List Nat)
    (p : Slice) (t : Fto.Lower.LegalCoordinates.Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (i : Index bs 4 deny) (r : Edge),
        Fto.Fibre.sameBase (point (head bs 4 deny) (i,0,r))
          (bodyAt (fiber p t q) e)) := by
  intro hs
  let h := fun j : Fin (allWords 4).length => (allWords 4)[j.val]
  have supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (j : Fin (allWords 4).length) (r : Edge),
        Fto.Fibre.sameBase (point h (j,0,r)) (bodyAt (fiber p t q) e) := by
    intro q e
    obtain ⟨i,r,hr⟩ := hs q e
    obtain ⟨j,hj,he⟩ := List.getElem_of_mem
      (all_mem 4 (head bs 4 deny i) (head_cost bs 4 deny i))
    refine ⟨⟨j,hj⟩,r,?_⟩
    change Fto.Fibre.sameBase (point h (⟨j,hj⟩,0,r)) _
    have hh : h ⟨j,hj⟩ = head bs 4 deny i := he
    have hp : point h (⟨j,hj⟩,0,r) = point (head bs 4 deny) (i,0,r) := by
      unfold point start
      rw [hh]
    rw [hp]
    exact hr
  have hn := head_supply_lower_bound _ h p t supply
  rw [length_four] at hn
  omega

private theorem fin_bound {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hn : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have h := hn.length_le_of_subset (show (List.finRange n).map f ⊆ List.finRange m from
    fun x _ => List.mem_finRange x)
  simpa only [List.length_map, List.length_finRange] using h

/-- Allow a different head, corner key and trit for each body. Distinct
    physical bases still require distinct (head, key) pairs. -/
theorem variable_key_supply_bound (n : Nat) (head : Fin n → List Move)
    (p : Slice) (t : Fto.Lower.LegalCoordinates.Position)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (i : Fin n) (z : Shell.Index × Edge),
        Fto.Fibre.sameBase (point head (i,z)) (bodyAt (fiber p t q) e)) :
    94864000 ≤ n := by
  classical
  let i := fun q e => Classical.choose (supply q e)
  let z := fun q e => Classical.choose (Classical.choose_spec (supply q e))
  have hb (q e) : Fto.Fibre.sameBase (point head (i q e,z q e))
      (bodyAt (fiber p t q) e) :=
    Classical.choose_spec (Classical.choose_spec (supply q e))
  let q := fun x : Fin 88519495680000 =>
    (⟨x.val / 239500800, by have := x.isLt; omega⟩ : Fin 369600)
  let e := fun x : Fin 88519495680000 => (⟨x.val % 239500800, by omega⟩ : Fin 239500800)
  let f := fun x : Fin 88519495680000 =>
    (⟨(i (q x) (e x)).val * 933120 + (z (q x) (e x)).1.val * 81 +
      (z (q x) (e x)).2.val, by
      have := (i (q x) (e x)).isLt
      have := (z (q x) (e x)).1.isLt
      have := (z (q x) (e x)).2.isLt
      omega⟩ : Fin (n * 933120))
  have hf : Function.Injective f := by
    intro x y h
    have hh := congrArg Fin.val h
    change (i (q x) (e x)).val * 933120 + (z (q x) (e x)).1.val * 81 +
        (z (q x) (e x)).2.val =
      (i (q y) (e y)).val * 933120 + (z (q y) (e y)).1.val * 81 +
        (z (q y) (e y)).2.val at hh
    have h1 := (z (q x) (e x)).1.isLt
    have h2 := (z (q y) (e y)).1.isLt
    have h3 := (z (q x) (e x)).2.isLt
    have h4 := (z (q y) (e y)).2.isLt
    have hi : i (q x) (e x) = i (q y) (e y) := Fin.ext (by omega)
    have hz : z (q x) (e x) = z (q y) (e y) := Prod.ext
      (Fin.ext (by omega)) (Fin.ext (by omega))
    have hbase : Fto.Fibre.sameBase (bodyAt (fiber p t (q x)) (e x))
        (bodyAt (fiber p t (q y)) (e y)) := by
      intro j hj
      have hx := hb (q x) (e x) j hj
      have hy := hb (q y) (e y) j hj
      rw [hi,hz] at hx
      exact hx.symm.trans hy
    obtain ⟨hq,he⟩ := base_coordinates p t _ _ _ _ hbase
    have hq' := congrArg Fin.val hq
    have he' := congrArg Fin.val he
    change x.val / 239500800 = y.val / 239500800 at hq'
    change x.val % 239500800 = y.val % 239500800 at he'
    exact Fin.ext (by omega)
  have hn := fin_bound f hf
  omega

theorem no_four_turn_variable_supply (p : Slice) (t : Fto.Lower.LegalCoordinates.Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ w ∈ allWords 4, ∃ z : Shell.Index × Edge,
        Fto.Fibre.sameBase (point (fun _ : Unit => w) ((),z))
          (bodyAt (fiber p t q) e)) := by
  intro hs
  let h := fun j : Fin (allWords 4).length => (allWords 4)[j.val]
  have supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (i : Fin (allWords 4).length) (z : Shell.Index × Edge),
        Fto.Fibre.sameBase (point h (i,z)) (bodyAt (fiber p t q) e) := by
    intro q e
    obtain ⟨w,hw,z,hz⟩ := hs q e
    obtain ⟨j,hj,he⟩ := List.getElem_of_mem hw
    refine ⟨⟨j,hj⟩,z,?_⟩
    change Fto.Fibre.sameBase (point (fun _ : Unit => w) ((),z)) _ at hz
    have hp : point h (⟨j,hj⟩,z) = point (fun _ : Unit => w) ((),z) := by
      unfold point start
      rw [show h ⟨j,hj⟩ = w from he]
    rw [hp]
    exact hz
  have hn := variable_key_supply_bound _ h p t supply
  rw [length_four] at hn
  omega

#print axioms whole_slice
#print axioms no_four_turn_supply
#print axioms variable_key_supply_bound
#print axioms no_four_turn_variable_supply
end Fto.Construct23.WholeScheduleCriterion
