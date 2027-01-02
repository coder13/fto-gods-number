import WholeSliceCornerBank
import SerialCapacity

/-! Capacity obstruction to the uniform long-corner-bank anchor supply. -/
namespace Fto.Construct23.UniformAnchorCapacity
open Fto Fto.Fibre Fto.Lower.LegalCoordinates
open Fto.Construct23.NamedSlicePortfolio Fto.Construct23.Guard221Symmetry
open Fto.Construct23.SerialCapacity

private theorem map_nodup {α β : Type} {f : α → β} (inj : Function.Injective f)
    (xs : List α) (h : xs.Nodup) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    obtain ⟨ha,hxs⟩ := List.nodup_cons.mp h
    apply List.nodup_cons.mpr
    refine ⟨?_, ih hxs⟩
    intro hm
    obtain ⟨b,hb,he⟩ := List.mem_map.mp hm
    exact ha (inj he ▸ hb)

private def pairs {α β : Type} : List α → List β → List (α × β)
  | [], _ => []
  | a :: xs, ys => ys.map (fun b => (a,b)) ++ pairs xs ys

private theorem mem_pairs {α β : Type} (xs : List α) (ys : List β) (a : α) (b : β) :
    (a,b) ∈ pairs xs ys → a ∈ xs ∧ b ∈ ys := by
  induction xs with
  | nil => simp [pairs]
  | cons x xs ih =>
    intro h
    rcases List.mem_append.mp h with h | h
    · obtain ⟨v,hv,he⟩ := List.mem_map.mp h
      cases he
      exact ⟨by simp,hv⟩
    · obtain ⟨ha,hb⟩ := ih h
      exact ⟨List.mem_cons_of_mem _ ha,hb⟩

private theorem pairs_nodup {α β : Type} (xs : List α) (ys : List β)
    (hx : xs.Nodup) (hy : ys.Nodup) : (pairs xs ys).Nodup := by
  induction xs with
  | nil => simp [pairs]
  | cons x xs ih =>
    obtain ⟨hn,hs⟩ := List.nodup_cons.mp hx
    apply List.nodup_append.mpr
    refine ⟨map_nodup (fun _ _ h => congrArg Prod.snd h) _ hy, ih hs, ?_⟩
    intro a ha b hb eq
    obtain ⟨v,_,hv⟩ := List.mem_map.mp ha
    subst b
    rw [← hv] at hb
    exact hn (mem_pairs xs ys x v hb).1

private theorem pairs_length {α β : Type} (xs : List α) (ys : List β) :
    (pairs xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [pairs]
  | cons x xs ih =>
    simp only [pairs, List.length_append, List.length_map, ih, List.length_cons,
      Nat.succ_mul]
    omega


noncomputable section

private def point (p : Slice) (t : Position) (x : Fin 369600 × Fin 239500800) : State :=
  join (bodyAt (fiber p t x.1) x.2) (corner 0)

private theorem point_injective (p : Slice) (t : Position) :
    Function.Injective (point p t) := by
  intro x y h
  have hb : sameBase (bodyAt (fiber p t x.1) x.2)
      (bodyAt (fiber p t y.1) y.2) := by
    intro j hj
    have he := congrFun h j
    simpa only [point, join, show ¬ j.val < 24 by omega, ↓reduceIte] using he
  obtain ⟨hq,he⟩ := base_coordinates p t _ _ _ _ hb
  exact Prod.ext hq he

private def points (p : Slice) (t : Position) : List State :=
  (pairs (List.finRange 369600) (List.finRange 239500800)).map (point p t)

private theorem points_nodup (p : Slice) (t : Position) : (points p t).Nodup :=
  map_nodup (point_injective p t) _ (pairs_nodup _ _ (List.nodup_finRange _) (List.nodup_finRange _))

private theorem points_length (p : Slice) (t : Position) :
    (points p t).length = 88519495680000 := by
  simp only [points, List.length_map, pairs_length, List.length_finRange]

private theorem points_covered (p : Slice) (t : Position)
    (h : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      within (join (bodyAt (fiber p t q) e) (corner 0)) 10) :
    ∀ s ∈ points p t, within s 10 := by
  intro s hs
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp hs
  exact h _ _

/-- The ten-turn obstruction holds even if the chosen corners and
    physical representatives vary arbitrarily with the base. -/
theorem no_ten_turn_base_representatives (p : Slice) (t : Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ b : State,
      sameBase b (bodyAt (fiber p t q) e) ∧ within b 10) := by
  classical
  intro h
  let rep := fun x : Fin 369600 × Fin 239500800 => (h x.1 x.2).choose
  have hb (x) : sameBase (rep x) (bodyAt (fiber p t x.1) x.2) :=
    (h x.1 x.2).choose_spec.1
  have hc (x) : within (rep x) 10 := (h x.1 x.2).choose_spec.2
  have inj : Function.Injective rep := by
    intro x y he
    have hh : sameBase (bodyAt (fiber p t x.1) x.2)
        (bodyAt (fiber p t y.1) y.2) := by
      intro j hj
      exact (hb x j hj).symm.trans ((congrFun he j).trans (hb y j hj))
    obtain ⟨hq,he⟩ := base_coordinates p t _ _ _ _ hh
    exact Prod.ext hq he
  let indices := pairs (List.finRange 369600) (List.finRange 239500800)
  have hn : (indices.map rep).Nodup :=
    map_nodup inj _ (pairs_nodup _ _ (List.nodup_finRange _) (List.nodup_finRange _))
  have hl : (indices.map rep).length = 88519495680000 := by
    simp only [indices, List.length_map, pairs_length, List.length_finRange]
  have bound := coverage_bound (fun r w => run (frame r) w)
    (fun r w => normal_run (frame r) w) (indices.map rep) hn 10
    (by
      intro s hs
      obtain ⟨x,_,rfl⟩ := List.mem_map.mp hs
      exact within_reachable (hc x))
  have small : capacity 10 * 12 < 88519495680000 := by decide +kernel
  omega

/-- Even one corner per canonical base cannot all be reached in ten turns. -/
theorem no_ten_turn_anchors (p : Slice) (t : Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800,
      within (join (bodyAt (fiber p t q) e) (corner 0)) 10) := by
  intro h
  have hc := coverage_bound (fun r w => run (frame r) w)
    (fun r w => normal_run (frame r) w) (points p t) (points_nodup p t) 10
    (fun s hs => within_reachable (points_covered p t h s hs))
  rw [points_length] at hc
  have hn : capacity 10 * 12 < 88519495680000 := by decide +kernel
  omega

/-- The uniform shared-bank criterion at 23 cannot have a word of
    length at least 13 if it requires a corner-zero anchor at every base. -/
theorem no_long_uniform_word (p : Slice) (t : Position)
    (words : Fin 11520 → List Move) (i : Fin 11520)
    (long : 13 ≤ (words i).length) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ d,
      within (join (bodyAt (fiber p t q) e) (corner 0)) d ∧
      ∀ j, (words j).length + d ≤ 23) := by
  intro h
  apply no_ten_turn_anchors p t
  intro q e
  obtain ⟨d,hd,hc⟩ := h q e
  exact weaken hd (by have := hc i; omega)

/-- Changing the anchor representative cannot rescue a globally charged
    shared bank containing a word of length thirteen or more. -/
theorem no_long_shared_bank (p : Slice) (t : Position)
    (words : Fin 11520 → List Move) (i : Fin 11520)
    (long : 13 ≤ (words i).length) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ b : State, ∃ d,
      sameBase b (bodyAt (fiber p t q) e) ∧ within b d ∧
      ∀ j, (words j).length + d ≤ 23) := by
  intro h
  apply no_ten_turn_base_representatives p t
  intro q e
  obtain ⟨b,d,hb,hd,hc⟩ := h q e
  exact ⟨b,hb,weaken hd (by have := hc i; omega)⟩

private theorem flat_uniform_length {α β : Type} (xs : List α)
    (f : α → List β) (n : Nat) (h : ∀ x ∈ xs, (f x).length = n) :
    (xs.flatMap f).length = xs.length * n := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    have ha := h a (by simp)
    have ht : ∀ x ∈ xs, (f x).length = n := fun x hx => h x (by simp [hx])
    simp only [List.flatMap_cons, List.length_append, ha, ih ht,
      List.length_cons, Nat.succ_mul]
    omega

/-- All physical states reachable via a ten-turn anchor and one
    catalogue tail are contained in this finite over-approximation. -/
private theorem tail_capacity (tails : List (List Move)) (xs : List State)
    (distinct : xs.Nodup)
    (covered : ∀ s ∈ xs, ∃ b w, within b 10 ∧ w ∈ tails ∧ run b w = s) :
    xs.length ≤ capacity 10 * 12 * tails.length := by
  classical
  let mids := outputs (fun r w => run (frame r) w) 10
  have sub : xs ⊆ mids.flatMap (fun b => tails.map (run b)) := by
    intro s hs
    obtain ⟨b,w,hb,hw,he⟩ := covered s hs
    obtain ⟨r,u,hu,hr⟩ := within_reachable hb
    apply List.mem_flatMap.mpr
    refine ⟨b, ?_, List.mem_map.mpr ⟨w,hw,he⟩⟩
    apply List.mem_flatMap.mpr
    refine ⟨r,List.mem_finRange _, ?_⟩
    exact List.mem_map.mpr
      ⟨normal u,normalized_in_words 10 u hu,(normal_run (frame r) u).trans hr⟩
  have hl : (mids.flatMap (fun b => tails.map (run b))).length =
      capacity 10 * 12 * tails.length := by
    rw [flat_uniform_length mids _ tails.length (by intro x hx; simp)]
    simp only [mids, outputs_length]
  exact Nat.le_trans (distinct.length_le_of_subset sub) (Nat.le_of_eq hl)

/-- Even allowing a choice of representative and a different tail for
    each base, twenty fixed tails after ten-turn anchors cannot reach all
    canonical bases of a named slice. -/
theorem no_small_tail_catalogue (p : Slice) (t : Position)
    (tails : List (List Move)) (small : tails.length ≤ 20) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ s : State,
      (∃ b w, within b 10 ∧ w ∈ tails ∧ run b w = s) ∧
      sameBase s (bodyAt (fiber p t q) e)) := by
  classical
  intro h
  let rep := fun x : Fin 369600 × Fin 239500800 => (h x.1 x.2).choose
  have hr (x) : ∃ b w, within b 10 ∧ w ∈ tails ∧ run b w = rep x :=
    (h x.1 x.2).choose_spec.1
  have hb (x) : sameBase (rep x) (bodyAt (fiber p t x.1) x.2) :=
    (h x.1 x.2).choose_spec.2
  have inj : Function.Injective rep := by
    intro x y he
    have hh : sameBase (bodyAt (fiber p t x.1) x.2)
        (bodyAt (fiber p t y.1) y.2) := by
      intro j hj
      exact (hb x j hj).symm.trans ((congrFun he j).trans (hb y j hj))
    obtain ⟨hq,he⟩ := base_coordinates p t _ _ _ _ hh
    exact Prod.ext hq he
  let indices := pairs (List.finRange 369600) (List.finRange 239500800)
  have hn : (indices.map rep).Nodup :=
    map_nodup inj _ (pairs_nodup _ _ (List.nodup_finRange _) (List.nodup_finRange _))
  have hl : (indices.map rep).length = 88519495680000 := by
    simp only [indices, List.length_map, pairs_length, List.length_finRange]
  have bound := tail_capacity tails (indices.map rep) hn (by
    intro s hs
    obtain ⟨x,_,rfl⟩ := List.mem_map.mp hs
    exact hr x)
  rw [hl] at bound
  have hle : capacity 10 * 12 * tails.length ≤ capacity 10 * 12 * 20 :=
    Nat.mul_le_mul_left _ small
  have hlt : capacity 10 * 12 * 20 < 88519495680000 := by decide +kernel
  omega

/-- The over-approximation prices each tail separately. The prefix can
    reach any physical frame within the remaining literal turn budget. -/
def pricedOutputs (tails : List (List Move)) : List State :=
  tails.flatMap fun w =>
    (outputs (fun r u => run (frame r) u) (23 - w.length)).map
      (fun b => run b w)

def pricedCapacity (tails : List (List Move)) : Nat :=
  (tails.map fun w => capacity (23 - w.length) * 12).sum

private theorem priced_length (tails : List (List Move)) :
    (pricedOutputs tails).length = pricedCapacity tails := by
  induction tails with
  | nil => rfl
  | cons w ws ih =>
    simp only [pricedOutputs, List.flatMap_cons, List.length_append,
      List.length_map, outputs_length, pricedCapacity, List.map_cons,
      List.sum_cons] at *
    rw [ih]

/-- Every priced prefix/tail endpoint lies in the finite over-approximation.
    Repeated tails and overlapping endpoints are deliberately overcounted. -/
theorem priced_capacity_bound (tails : List (List Move)) (xs : List State)
    (distinct : xs.Nodup)
    (covered : ∀ s ∈ xs, ∃ b w, w ∈ tails ∧ within b (23 - w.length) ∧
      run b w = s) : xs.length ≤ pricedCapacity tails := by
  classical
  have sub : xs ⊆ pricedOutputs tails := by
    intro s hs
    obtain ⟨b,w,hw,hb,he⟩ := covered s hs
    obtain ⟨r,u,hu,hr⟩ := within_reachable hb
    apply List.mem_flatMap.mpr
    refine ⟨w,hw,List.mem_map.mpr ⟨b, ?_, he⟩⟩
    apply List.mem_flatMap.mpr
    refine ⟨r,List.mem_finRange _, ?_⟩
    exact List.mem_map.mpr
      ⟨normal u,normalized_in_words _ u hu,(normal_run (frame r) u).trans hr⟩
  exact Nat.le_trans (distinct.length_le_of_subset sub) (Nat.le_of_eq (priced_length tails))

/-- A sufficient numerical veto for a variable-price tail catalogue on
    an entire named slice. No corner or palette freeness is assumed. -/
theorem priced_catalogue_obstruction (p : Slice) (t : Position)
    (tails : List (List Move)) (small : pricedCapacity tails < 88519495680000) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ s : State,
      (∃ b w, w ∈ tails ∧ within b (23 - w.length) ∧ run b w = s) ∧
      sameBase s (bodyAt (fiber p t q) e)) := by
  classical
  intro h
  let rep := fun x : Fin 369600 × Fin 239500800 => (h x.1 x.2).choose
  have hr (x) : ∃ b w, w ∈ tails ∧ within b (23 - w.length) ∧ run b w = rep x :=
    (h x.1 x.2).choose_spec.1
  have hb (x) : sameBase (rep x) (bodyAt (fiber p t x.1) x.2) :=
    (h x.1 x.2).choose_spec.2
  have inj : Function.Injective rep := by
    intro x y he
    have hh : sameBase (bodyAt (fiber p t x.1) x.2)
        (bodyAt (fiber p t y.1) y.2) := by
      intro j hj
      exact (hb x j hj).symm.trans ((congrFun he j).trans (hb y j hj))
    obtain ⟨hq,he⟩ := base_coordinates p t _ _ _ _ hh
    exact Prod.ext hq he
  let indices := pairs (List.finRange 369600) (List.finRange 239500800)
  have hn : (indices.map rep).Nodup :=
    map_nodup inj _ (pairs_nodup _ _ (List.nodup_finRange _) (List.nodup_finRange _))
  have hl : (indices.map rep).length = 88519495680000 := by
    simp only [indices, List.length_map, pairs_length, List.length_finRange]
  have bound := priced_capacity_bound tails (indices.map rep) hn (by
    intro s hs
    obtain ⟨x,_,rfl⟩ := List.mem_map.mp hs
    exact hr x)
  omega

/-- A tail that fixes every base cannot enlarge the reachable base
    inventory at all. The tail catalogue may be infinite. -/
theorem no_base_fixed_long_tails (p : Slice) (t : Position)
    (allowed : List Move → Prop)
    (fixed : ∀ w, allowed w → ∀ b : State, sameBase (run b w) b) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ b : State, ∃ w : List Move,
      allowed w ∧ 13 ≤ w.length ∧ within b (23 - w.length) ∧
      sameBase (run b w) (bodyAt (fiber p t q) e)) := by
  intro h
  apply no_ten_turn_base_representatives p t
  intro q e
  obtain ⟨b,w,hw,hl,hb,ha⟩ := h q e
  refine ⟨b, ?_, weaken hb (by omega)⟩
  exact fun j hj => (fixed w hw b j hj).symm.trans (ha j hj)

end
end Fto.Construct23.UniformAnchorCapacity
#print axioms Fto.Construct23.UniformAnchorCapacity.no_ten_turn_anchors
#print axioms Fto.Construct23.UniformAnchorCapacity.no_long_uniform_word

#print axioms Fto.Construct23.UniformAnchorCapacity.no_ten_turn_base_representatives

#print axioms Fto.Construct23.UniformAnchorCapacity.no_long_shared_bank

#print axioms Fto.Construct23.UniformAnchorCapacity.no_small_tail_catalogue

#print axioms Fto.Construct23.UniformAnchorCapacity.priced_catalogue_obstruction

#print axioms Fto.Construct23.UniformAnchorCapacity.no_base_fixed_long_tails
