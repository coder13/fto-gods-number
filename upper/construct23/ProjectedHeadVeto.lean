import ProjectedHead21
import NamedSlicePortfolio

/-! Capacity veto for the fixed-frame 9 + 8 + 4 projected-head schedule. -/
namespace Fto.Construct23.ProjectedHeadVeto
open Fto Fto.Construct23.ProjectedHead21
open Fto.Fibre Fto.Construct23.FixedBodyPortfolio
open Fto.Construct23.GuardSideCodec
open Fto.Construct23.NamedSlicePortfolio Fto.Construct23.Guard221Symmetry
open Fto.Construct23.GuardSliceFiber Fto.Fibre Fto.Lower.LegalCoordinates

set_option maxHeartbeats 2000000
set_option maxRecDepth 5000

private theorem erase_le {α : Type} [BEq α] (xs : List α) :
    xs.eraseDups.length ≤ xs.length := by
  cases xs with
  | nil => exact Nat.le_refl _
  | cons a xs =>
    rw [List.eraseDups_cons, List.length_cons, List.length_cons]
    have ih := erase_le (xs.filter (fun b => !b == a))
    have hf := List.length_filter_le (fun b => !b == a) xs
    omega
termination_by xs.length
decreasing_by
  simp_wf
  have := List.length_filter_le (fun b => !b == a) xs
  omega

private theorem expanded_length (xs : List Key) :
    (xs.flatMap (fun k => (List.finRange 16).map (advance k))).length =
      xs.length * 16 := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    simp only [List.flatMap_cons,List.length_append,List.length_map,
      List.length_finRange,List.length_cons,ih]
    omega

theorem reach_length (seed : List Key) (n : Nat) :
    (reach seed n).length ≤ 17^n * seed.length := by
  induction n with
  | zero => simpa only [reach, Nat.pow_zero, Nat.one_mul] using erase_le seed
  | succ n ih =>
    have hh := erase_le ((reach seed n) ++ (reach seed n).flatMap
      (fun k => (List.finRange 16).map (advance k)))
    rw [List.length_append, expanded_length] at hh
    change (((reach seed n) ++ (reach seed n).flatMap
      (fun k => (List.finRange 16).map (advance k))).eraseDups).length ≤ _
    calc
      _ ≤ 17 * (reach seed n).length := by omega
      _ ≤ 17 * (17^n * seed.length) := Nat.mul_le_mul_left 17 ih
      _ = _ := by rw [Nat.pow_succ]; ac_rfl

theorem seeds_length : seeds.length ≤ 11520 := by
  unfold seeds
  have h := erase_le ((List.finRange 11520).filterMap entry)
  have g := List.length_filterMap_le entry (List.finRange 11520)
  simp only [List.length_finRange] at g
  omega

theorem head_capacity : (reach seeds 8).length ≤ 80360725720320 := by
  have h := reach_length seeds 8
  have g := seeds_length
  have hh := Nat.mul_le_mul_left (17^8) g
  omega

private theorem site_cover : ∀ j : Site, 24 ≤ j.val →
    keep j ∨ Projection.centre false j := by decide +kernel

private theorem fixed_slot : ∀ j : Site, Projection.centre false j →
    ∃ i : Fin 12, slot true i = j := by decide +kernel

noncomputable def candidate (p : Slice) (t : Position) (q : Fin 369600) (e : Fin 239500800) : State :=
  join (bodyAt (fiber p t q) e) (corner 0)

theorem candidate_key_inj (p : Slice) (hp : p.side = true) (t : Position)
    (ht : sliceMatch p t.val) :
    Function.Injective (fun z : Fin 369600 × Fin 239500800 =>
      key (candidate p t z.1 z.2)) := by
  intro a b h
  have ha := (canonical_join p t ht a.1 a.2 0).2
  have hb := (canonical_join p t ht b.1 b.2 0).2
  change sliceMatch p (candidate p t a.1 a.2) at ha
  change sliceMatch p (candidate p t b.1 b.2) at hb
  have hk := (key_iff _ _).1 h
  have hh : sameBase (bodyAt (fiber p t a.1) a.2) (bodyAt (fiber p t b.1) b.2) := by
    intro j hj
    have he : candidate p t a.1 a.2 j = candidate p t b.1 b.2 j := by
      rcases site_cover j hj with h | h
      · exact hk j h
      · obtain ⟨i,hi⟩ := fixed_slot j h
        rw [← hi]
        have ha' := ha i
        have hb' := hb i
        rw [hp] at ha' hb'
        exact ha'.trans hb'.symm
    simpa only [candidate,join,show ¬ j.val < 24 by omega, ↓reduceIte] using he
  obtain ⟨hq,he⟩ := base_coordinates p t _ _ _ _ hh
  exact Prod.ext hq he

private theorem fin_bound {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hn : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have h := hn.length_le_of_subset
    (show (List.finRange n).map f ⊆ List.finRange m from
      fun x _ => List.mem_finRange x)
  simpa only [List.length_map,List.length_finRange] using h

private theorem list_capacity {α : Type} [BEq α] [LawfulBEq α] {n : Nat}
    (xs : List α) (k : Fin n → α) (hi : Function.Injective k)
    (hm : ∀ i, k i ∈ xs) : n ≤ xs.length := by
  let f := fun i => (⟨List.idxOf (k i) xs, List.idxOf_lt_length_of_mem (hm i)⟩ :
    Fin xs.length)
  have hf : Function.Injective f := by
    intro x y he
    have hv : List.idxOf (k x) xs = List.idxOf (k y) xs := congrArg Fin.val he
    apply hi
    have hx := List.getElem_idxOf (List.idxOf_lt_length_of_mem (hm x))
    have hy := List.getElem_idxOf (List.idxOf_lt_length_of_mem (hm y))
    simp only [hv] at hx
    exact hx.symm.trans hy
  exact fin_bound f hf

/-- Even granting arbitrary choices of the short B tail and one lift for
    each head key, this fixed-frame architecture cannot supply a whole
    true-side named slice. Symmetry and other schedules are excluded. -/
theorem no_slice_key_supply (p : Slice) (hp : p.side = true) (t : Position)
    (ht : sliceMatch p t.val) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800,
      key (candidate p t q e) ∈ reach seeds 8) := by
  classical
  intro hs
  let qs := fun x : Fin 88519495680000 =>
    (⟨x.val / 239500800, by have := x.isLt; omega⟩ : Fin 369600)
  let es := fun x : Fin 88519495680000 =>
    (⟨x.val % 239500800, by omega⟩ : Fin 239500800)
  let ky := fun x => key (candidate p t (qs x) (es x))
  have hm (x) : ky x ∈ reach seeds 8 := hs _ _
  have hi : Function.Injective ky := by
    intro x y hk
    have hab : (qs x, es x) = (qs y, es y) := candidate_key_inj p hp t ht hk
    have hq := congrArg (fun z : Fin 369600 × Fin 239500800 => z.1.val) hab
    have he' := congrArg (fun z : Fin 369600 × Fin 239500800 => z.2.val) hab
    change x.val / 239500800 = y.val / 239500800 at hq
    change x.val % 239500800 = y.val % 239500800 at he'
    apply Fin.ext
    omega
  have hh := list_capacity (reach seeds 8) ky hi hm
  have hb := head_capacity
  omega

/-- The key veto implies a physical route veto on the literal named slice.
    Here the initial A run has zero trit, the middle is unrestricted, and
    the final B run has zero trit. -/
theorem no_slice_route_supply (p : Slice) (hp : p.side = true) (t : Position)
    (ht : sliceMatch p t.val) :
    ¬ (∀ s, legal s → sliceMatch p s →
      ∃ (a : Core 9) (w : List Move) (b : Core 4), w.length ≤ 8 ∧
        run (run (start a) w) (tailWord b) = s) := by
  intro hs
  apply no_slice_key_supply p hp t ht
  intro q e
  have hc := canonical_join p t ht q e 0
  obtain ⟨a,w,b,hw,he⟩ := hs (candidate p t q e) hc.1 hc.2
  have hn := necessary a w hw b
  rw [he] at hn
  exact hn

#print axioms no_slice_route_supply
#print axioms no_slice_key_supply
#print axioms head_capacity
end Fto.Construct23.ProjectedHeadVeto
