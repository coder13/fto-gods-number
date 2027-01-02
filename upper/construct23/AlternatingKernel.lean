import VariableCheckerScores8
import BOrbitForest

/-! Reusable physical linkage for priced heads followed by an A orbit.
    Heads may interleave either board. The caller supplies their generator. -/
namespace Fto.Construct23.AlternatingKernel
open Fto Fto.Algebra Fto.Construct23.FullBPhysical
open Fto.Construct23.VariableCheckerScores8 Fto.Construct23.ArrivalUnion
open Fto.Construct23.WholeSliceCornerBank

noncomputable section

def start {I : Type} (head : I → List Move) (i : I) : State := run solved (head i)

def point {I : Type} (head : I → List Move) (z : I × (Shell.Index × Edge)) : State :=
  run (start head z.1) ((wordAt z.2.1 z.2.2).map move)

theorem start_spec {I : Type} (head : I → List Move) (i : I) :
    legal (start head i) ∧ within (start head i) (head i).length :=
  ⟨⟨head i,rfl⟩,back (head i),by simp only [back_length, Nat.le_refl],by
    rw [start,ArrivalUnion.undo]
    exact solved_goal⟩

theorem point_cost {I : Type} (head : I → List Move) (i : I)
    (z : Shell.Index × Edge) (d : Nat)
    (hz : Fto.Construct23.BOrbitForest.shortKey d z) :
    legal (point head (i,z)) ∧ within (point head (i,z)) ((head i).length + d) := by
  obtain ⟨u,hu,hc,he⟩ := hz
  have eq : run (start head i) (u.map move) = point head (i,z) :=
    Algebra.sameRun (hc.trans (wordAt_spec z.1 z.2).2.1.symm)
      (he.trans (wordAt_spec z.1 z.2).2.2.symm) _
  refine ⟨legal_run (start_spec head i).1 _,back (u.map move) ++ back (head i),?_,?_⟩
  · rw [List.length_append,back_length,back_length,List.length_map]
    omega
  · rw [← eq,run_append,ArrivalUnion.undo,start,ArrivalUnion.undo]
    exact solved_goal

theorem point_injective {I : Type} (head : I → List Move)
    (sep : Function.Injective (fun i => code (start head i))) :
    Function.Injective (point head) := by
  rintro ⟨i,c,e⟩ ⟨j,d,f⟩ h
  have hij : i = j := by
    apply sep
    have hh := congrArg code h
    change code (run (start head i) ((wordAt c e).map move)) =
      code (run (start head j) ((wordAt d f).map move)) at hh
    simpa only [code_word] using hh
  subst j
  have hk := (Fto.Construct23.BOrbitKey.legal_key (start_spec head i).1).1 h
  have hc : c = d := by
    apply Fto.Construct23.FingerprintOrdering.key_injective
    change Fto.Construct23.FingerprintFinite.key (Shell.perm c) =
      Fto.Construct23.FingerprintFinite.key (Shell.perm d)
    rw [← (wordAt_spec c e).2.1, ← (wordAt_spec d f).2.1, hk.1]
  have he : e = f := (wordAt_spec c e).2.2.symm.trans
    (hk.2.trans (wordAt_spec d f).2.2)
  exact Prod.ext rfl (Prod.ext hc he)

/-- A priced supply may use a different short A word for each corner,
    while retaining one common head and trit at each canonical base. -/
theorem whole_slice_priced {I : Type} (head : I → List Move)
    (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position)
    (ht : Fto.Construct23.Guard221Symmetry.sliceMatch p t.val) (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ (i : I) (r : Edge),
      (∀ c : Shell.Index, ∃ d, Fto.Construct23.BOrbitForest.shortKey d (c,r) ∧
        (head i).length + d ≤ k) ∧
      ∀ c : Shell.Index, Fto.Fibre.sameBase (point head (i,c,r))
        (Fto.Construct23.NamedSlicePortfolio.bodyAt
          (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) :
    ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s → within s k := by
  apply whole_slice_from_arrivals ht k
  intro q e
  obtain ⟨i,r,hc,hb⟩ := supply q e
  let a := fun c => point head (i,c,r)
  have ha (c) : legal (a c) ∧ within (a c) k := by
    obtain ⟨d,hd,hk⟩ := hc c
    obtain ⟨hl,hw⟩ := point_cost head i (c,r) d hd
    exact ⟨hl,weaken hw hk⟩
  refine ⟨a,fun _ => [],fun _ => k,
    fun c => (ha c).1, fun c => (ha c).2, ?_, ?_, ?_⟩
  · exact hb
  · intro c d h
    have hh : a c = a d := by
      funext j
      by_cases hj : j.val < 24
      · exact h j hj
      · exact (hb c j (by omega)).trans (hb d j (by omega)).symm
    have hk := (Fto.Construct23.BOrbitKey.legal_key (start_spec head i).1).1 hh
    apply Fto.Construct23.FingerprintOrdering.key_injective
    change Fto.Construct23.FingerprintFinite.key (Shell.perm c) =
      Fto.Construct23.FingerprintFinite.key (Shell.perm d)
    rw [← (wordAt_spec c r).2.1, ← (wordAt_spec d r).2.1, hk.1]
  · intro c
    simp

/-- Uniform eleven-turn tail as a special case. The generator and its
    physical heads are fixed independently of the target. -/
theorem whole_slice {I : Type} (head : I → List Move)
    (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position)
    (ht : Fto.Construct23.Guard221Symmetry.sliceMatch p t.val) (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ (i : I) (r : Edge),
      (head i).length + 11 ≤ k ∧
      ∀ c : Shell.Index, Fto.Fibre.sameBase (point head (i,c,r))
        (Fto.Construct23.NamedSlicePortfolio.bodyAt
          (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) :
    ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s → within s k := by
  apply whole_slice_priced head p t ht k
  intro q e
  obtain ⟨i,r,hk,hb⟩ := supply q e
  exact ⟨i,r,(fun c => ⟨11,⟨wordAt c r,(wordAt_spec c r).1,
    (wordAt_spec c r).2.1,(wordAt_spec c r).2.2⟩,hk⟩),hb⟩

/-- Each corner may use a different head, key, exit and paired frame.
    Separation and alignment are required in the final physical frame. -/
theorem whole_slice_mixed {I : Type} (head : I → List Move)
    (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position)
    (ht : Fto.Construct23.Guard221Symmetry.sliceMatch p t.val) (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (i : Fin 11520 → I) (z : Fin 11520 → Shell.Index × Edge)
          (d : Fin 11520 → Nat) (w : Fin 11520 → List Move)
          (g : Fin 11520 → Symmetry.Index),
        (∀ c, Fto.Construct23.BOrbitForest.shortKey (d c) (z c)) ∧
        (∀ c, (head (i c)).length + d c + (w c).length ≤ k) ∧
        (∀ c, Fto.Fibre.sameBase
          (Symmetry.act (g c) (run (point head (i c,z c)) (w c)))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) ∧
        (∀ c f, Fto.Fibre.sameCorners
          (Symmetry.act (g c) (run (point head (i c,z c)) (w c)))
          (Symmetry.act (g f) (run (point head (i f,z f)) (w f))) → c = f)) :
    ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s → within s k := by
  apply whole_slice_from_paired ht k
  intro q e
  obtain ⟨i,z,d,w,g,hz,hk,hb,hs⟩ := supply q e
  exact ⟨fun c => point head (i c,z c),w,g,fun c => (head (i c)).length + d c,
    fun c => (point_cost head (i c) (z c) (d c) (hz c)).1,
    fun c => (point_cost head (i c) (z c) (d c) (hz c)).2,
    hb,hs,fun c => by
      change (w c).length + ((head (i c)).length + d c) ≤ k
      have := hk c
      omega⟩

private theorem fin_bound {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hn : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have h := hn.length_le_of_subset (show (List.finRange n).map f ⊆ List.finRange m from
    fun x _ => List.mem_finRange x)
  simpa only [List.length_map, List.length_finRange] using h

/-- A fixed finite head generator with a single common trit per base
    needs at least this many heads, even before charging turns. -/
theorem head_supply_lower_bound (n : Nat) (head : Fin n → List Move)
    (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ (i : Fin n) (r : Edge),
      Fto.Fibre.sameBase (point head (i,0,r))
        (Fto.Construct23.NamedSlicePortfolio.bodyAt
          (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) :
    1092833280000 ≤ n := by
  classical
  let i := fun q e => Classical.choose (supply q e)
  let r := fun q e => Classical.choose (Classical.choose_spec (supply q e))
  have hb (q e) : Fto.Fibre.sameBase (point head (i q e,0,r q e))
      (Fto.Construct23.NamedSlicePortfolio.bodyAt
        (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e) :=
    Classical.choose_spec (Classical.choose_spec (supply q e))
  let f := fun x : Fin 88519495680000 =>
    let q : Fin 369600 := ⟨x.val / 239500800, by have := x.isLt; omega⟩
    let e : Fin 239500800 := ⟨x.val % 239500800, by omega⟩
    (⟨(i q e).val * 81 + (r q e).val, by
      have := (i q e).isLt
      have := (r q e).isLt
      omega⟩ : Fin (n*81))
  have hf : Function.Injective f := by
    intro x y h
    let q := fun z : Fin 88519495680000 =>
      (⟨z.val / 239500800, by have := z.isLt; omega⟩ : Fin 369600)
    let e := fun z : Fin 88519495680000 => (⟨z.val % 239500800, by omega⟩ : Fin 239500800)
    have hh := congrArg Fin.val h
    change (i (q x) (e x)).val * 81 + (r (q x) (e x)).val =
      (i (q y) (e y)).val * 81 + (r (q y) (e y)).val at hh
    have hr : r (q x) (e x) = r (q y) (e y) := Fin.ext (by
      have := (r (q x) (e x)).isLt
      have := (r (q y) (e y)).isLt
      omega)
    have hi : i (q x) (e x) = i (q y) (e y) := Fin.ext (by
      have := (r (q x) (e x)).isLt
      have := (r (q y) (e y)).isLt
      omega)
    have hbase : Fto.Fibre.sameBase
        (Fto.Construct23.NamedSlicePortfolio.bodyAt
          (Fto.Construct23.NamedSlicePortfolio.fiber p t (q x)) (e x))
        (Fto.Construct23.NamedSlicePortfolio.bodyAt
          (Fto.Construct23.NamedSlicePortfolio.fiber p t (q y)) (e y)) := by
      intro j hj
      have hx := hb (q x) (e x) j hj
      have hy := hb (q y) (e y) j hj
      rw [hi,hr] at hx
      exact hx.symm.trans hy
    obtain ⟨hq,he⟩ := Fto.Construct23.NamedSlicePortfolio.base_coordinates p t _ _ _ _ hbase
    have hq' := congrArg Fin.val hq
    have he' := congrArg Fin.val he
    change x.val / 239500800 = y.val / 239500800 at hq'
    change x.val % 239500800 = y.val % 239500800 at he'
    exact Fin.ext (by omega)
  have h := fin_bound f hf
  omega

theorem no_small_head_supply (n : Nat) (hn : n < 1092833280000)
    (head : Fin n → List Move) (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position) :
    ¬ (∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ (i : Fin n) (r : Edge),
      Fto.Fibre.sameBase (point head (i,0,r))
        (Fto.Construct23.NamedSlicePortfolio.bodyAt
          (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) := by
  intro h
  have := head_supply_lower_bound n head p t h
  omega

#print axioms point_cost
#print axioms point_injective
#print axioms whole_slice
#print axioms whole_slice_priced
#print axioms head_supply_lower_bound
#print axioms no_small_head_supply
#print axioms whole_slice_mixed
end
end Fto.Construct23.AlternatingKernel
