import Family215

/-! Uniform physical projection fibres under reversible B transport. -/
namespace Fto.Construct23.ProjectionUniform
open Fto Fto.Construct23.Family215 Fto.Construct23.CheckerSideSwap
open Fto.Lower.FamilyRewrite
noncomputable section
open scoped Classical

def agrees (side : Site → Prop) (x y : State) : Prop :=
  ∀ i, side i → x i = y i

theorem agrees_run (side : Site → Prop)
    (closed : ∀ m, onB m → ∀ i, side i → side (src m i))
    {x y : State} (h : agrees side x y) (w : List Move)
    (hw : ∀ m ∈ w, onB m) : agrees side (run x w) (run y w) := by
  induction w generalizing x y with
  | nil => exact h
  | cons m w ih =>
    apply ih (fun i hi => h _ (closed m (hw m (by simp)) i hi))
      (fun j hj => hw j (by simp [hj]))

theorem agrees_run_iff (side : Site → Prop)
    (closed : ∀ m, onB m → ∀ i, side i → side (src m i))
    (x y : State) (w : List Move) (hw : ∀ m ∈ w, onB m) :
    agrees side (run x w) (run y w) ↔ agrees side x y := by
  constructor
  · intro h
    have backB : ∀ m ∈ back w, onB m := by
      have invB : ∀ m, onB m → onB (inverse m) := by decide +kernel
      intro m hm
      obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hm
      exact invB _ (hw _ (List.mem_reverse.mp hj))
    have q := agrees_run side closed h (back w) backB
    simpa only [cancel] using q
  · intro h
    exact agrees_run side closed h w hw

/-- Reindex a finite full-state inventory by a B word. The two projection
    fibres have equal size, including when the projection has stabilizers. -/
theorem equal_fibres (side : Site → Prop)
    (closed : ∀ m, onB m → ∀ i, side i → side (src m i))
    (xs : List State) (a b : State) (w : List Move)
    (hw : ∀ m ∈ w, onB m) (hab : run a w = b)
    (perm : (xs.map (fun s => run s w)).Perm xs) :
    xs.countP (fun s => decide (agrees side s a)) =
      xs.countP (fun s => decide (agrees side s b)) := by
  classical
  have eq : ∀ s, agrees side (run s w) b ↔ agrees side s a := by
    intro s
    rw [← hab]
    exact agrees_run_iff side closed s a w hw
  have h := perm.countP_eq (fun s => decide (agrees side s b))
  rw [List.countP_map] at h
  have hc : xs.countP ((fun s => decide (agrees side s b)) ∘ (fun s => run s w)) =
      xs.countP (fun s => decide (agrees side s a)) := by
    apply List.countP_congr
    intro s hs
    simp only [Function.comp_apply, decide_eq_true_eq]
    exact eq s
  exact hc.symm.trans h

theorem sides_closed :
    (∀ m, onB m → ∀ i, side0 i → side0 (src m i)) ∧
    (∀ m, onB m → ∀ i, side1 i → side1 (src m i)) := by
  decide +kernel

/-- Independent side projections are simultaneously realizable by one
    physical B word, with the joint 11-turn charge. -/
theorem mix_native (x : State) (u v : List Move)
    (hu : ∀ m ∈ u, onB m) (hv : ∀ m ∈ v, onB m) :
    ∃ w : List Move, (∀ m ∈ w, onB m) ∧ w.length ≤ 11 ∧
      agrees side0 (run x w) (run x u) ∧ agrees side1 (run x w) (run x v) := by
  obtain ⟨a,ha⟩ := lift_word u hu
  obtain ⟨b,hb⟩ := lift_word v hv
  obtain ⟨w,hw,h0,h1⟩ := b_mix_centers a b
  refine ⟨w.map bmove, ?_, by simpa only [List.length_map] using hw, ?_, ?_⟩
  · intro m hm
    obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
    exact bmove_onB k
  · rw [← ha]
    exact h0 x
  · rw [← hb]
    exact h1 x

/-- The projected orbit is the Cartesian product of its side orbits.
    Repeated colors and nonfree center stabilizers are allowed. -/
theorem center_product (x y z : State) :
    (∃ w, (∀ m ∈ w, onB m) ∧
      agrees side0 (run x w) y ∧ agrees side1 (run x w) z) ↔
      (∃ u, (∀ m ∈ u, onB m) ∧ agrees side0 (run x u) y) ∧
      (∃ v, (∀ m ∈ v, onB m) ∧ agrees side1 (run x v) z) := by
  constructor
  · rintro ⟨w,hw,h0,h1⟩
    exact ⟨⟨w,hw,h0⟩,⟨w,hw,h1⟩⟩
  · rintro ⟨⟨u,hu,h0⟩,⟨v,hv,h1⟩⟩
    obtain ⟨w,hw,_,ha,hb⟩ := mix_native x u v hu hv
    exact ⟨w,hw,(fun i hi => (ha i hi).trans (h0 i hi)),
      (fun i hi => (hb i hi).trans (h1 i hi))⟩

def bothSides (i : Site) : Prop := side0 i ∨ side1 i

theorem both_closed : ∀ m, onB m → ∀ i, bothSides i → bothSides (src m i) := by
  intro m hm i hi
  exact hi.elim (fun h => Or.inl (sides_closed.1 m hm i h))
    (fun h => Or.inr (sides_closed.2 m hm i h))

theorem agrees_both (x y : State) :
    agrees bothSides x y ↔ agrees side0 x y ∧ agrees side1 x y := by
  constructor
  · intro h
    exact ⟨fun i hi => h i (Or.inl hi), fun i hi => h i (Or.inr hi)⟩
  · intro h i hi
    exact hi.elim (h.1 i) (h.2 i)

#print axioms both_closed
#print axioms agrees_both
end
end Fto.Construct23.ProjectionUniform
