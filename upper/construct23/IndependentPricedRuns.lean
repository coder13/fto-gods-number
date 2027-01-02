import InterleavedProduct
import WeakSliceCore
import FullBPhysical

/-! Two independently priced zero-trit cores with a physical separator.
    Recover the separator on edges, the first core on a centre side, and
    the second core on paired corners. Repeated colours are respected. -/
namespace Fto.Construct23.IndependentPricedRuns
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.WeakSliceCore Fto.Construct23.FullBPhysical
open Fto.Construct23.InterleavedProduct

set_option maxHeartbeats 1600000
set_option maxRecDepth 3000

def be (f : Fin 4) (i : Fin 3) : Site := Orbit.pos 5 (ringSite 0 f i)

private theorem be_step : ∀ (m : Shift) f i,
    src (bmove m) (be f i) = be f (i + delta m f) := by decide +kernel
private theorem be_cover : ∀ j : Site, Projection.edge j → ∃ f i, j = be f i := by
  decide +kernel
private theorem ae_cover : ∀ j : Site, Projection.edge j → ∃ f i, j = ringSite 0 f i := by
  decide +kernel
private theorem bd_cover : ∀ j : Site, Projection.centre true j → ∃ f i, j = bRing f i := by
  decide +kernel

private theorem be_run (w : List Shift) (s : State) (f : Fin 4) (i : Fin 3) :
    run s (w.map bmove) (be f i) = s (be f (i + offset (eWord w) f)) := by
  induction w generalizing s i with
  | nil => simp [eWord, offset_zero, run]
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) _ = _
    rw [ih, step, be_step, eWord, offset_shift, tri_assoc]

theorem a_fixed (w : List Shift) (h : eWord w = 0) (s : State) :
    agree Projection.edge (run s (w.map move)) s := by
  intro j hj
  obtain ⟨f,i,rfl⟩ := ae_cover j hj
  simp only [Algebra.rings, h, offset_zero, Fin.add_zero]

theorem b_fixed (w : List Shift) (h : eWord w = 0) (s : State) :
    agree Projection.edge (run s (w.map bmove)) s ∧
    agree (Projection.centre true) (run s (w.map bmove)) s := by
  constructor
  · intro j hj
    obtain ⟨f,i,rfl⟩ := be_cover j hj
    simp only [be_run, h, offset_zero, Fin.add_zero]
  · intro j hj
    obtain ⟨f,i,rfl⟩ := bd_cover j hj
    simp only [WeakSliceCore.rings, h, offset_zero, Fin.add_zero]

theorem edge_stable : stable Projection.edge := fun m i hi => (Projection.stable false m i).1 hi
theorem centre_stable : stable (Projection.centre true) :=
  fun m i hi => (Projection.stable true m i).2 hi

/-- Only distinguish the visible centre signatures, not labelled actions
    which can agree on repeated colours. -/
noncomputable def aw (c : Shell.Index) := wordAt c 0
noncomputable def signature (c : Shell.Index) : State :=
  fun i => if Projection.centre true i then run solved ((aw c).map move) i else 0
def Left := {s : State // ∃ c, signature c = s}
noncomputable def rep (x : Left) : Shell.Index := Classical.choose x.property
theorem rep_spec (x : Left) : signature (rep x) = x.val := Classical.choose_spec x.property
noncomputable def u (x : Left) := (aw (rep x)).map move
noncomputable def w (c : Shell.Index) := (aw c).map bmove
def v (q : Fin 9) : List Move := if q.val < 8 then [bmove (Fin.ofNat 8 q.val)] else []

theorem left_sep : ∀ x x' : Left,
    agree (Projection.centre true) (run solved (u x)) (run solved (u x')) → x = x' := by
  intro x x' h
  apply Subtype.ext
  rw [← rep_spec x, ← rep_spec x']
  funext i
  by_cases hi : Projection.centre true i
  · simpa only [signature, if_pos hi, u] using h i hi
  · simp only [signature, if_neg hi]

theorem edge_sep : ∀ q q' : Fin 9,
    agree Projection.edge (run solved (v q)) (run solved (v q')) → q = q' := by
  unfold agree Projection.edge
  decide +kernel

theorem action_inj : Function.Injective (fun c => cWord (aw c)) := by
  intro a b h
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Shell.perm a) =
    Fto.Construct23.FingerprintFinite.key (Shell.perm b)
  rw [← (wordAt_spec a 0).2.1, ← (wordAt_spec b 0).2.1]
  exact congrArg Fto.Construct23.FingerprintFinite.key h

theorem family_injective :
    Function.Injective (fun z : (Fin 9 × Left) × Shell.Index =>
      emit solved u v w z.1.1 z.1.2 z.2) := by
  apply emit_injective_checker solved (by exact ⟨[], rfl⟩)
    u v aw true action_inj Projection.edge (Projection.centre true)
    edge_stable centre_stable
  · intro t x
    exact a_fixed _ (wordAt_spec _ _).2.2 t
  · intro t y
    exact (b_fixed _ (wordAt_spec _ _).2.2 t).1
  · intro t y
    exact (b_fixed _ (wordAt_spec _ _).2.2 t).2
  · exact edge_sep
  · exact left_sep

/-- A finite indexed version. Its only extra counting premise is that the
    visible centre signatures distinguish the shell indices. -/
noncomputable def leftIndex (c : Shell.Index) : Left := ⟨signature c, c, rfl⟩

theorem indexed_injective (hs : Function.Injective signature) :
    Function.Injective (fun z : (Fin 9 × Shell.Index) × Shell.Index =>
      emit solved u v w z.1.1 (leftIndex z.1.2) z.2) := by
  intro a b hab
  have hh : ((a.1.1, leftIndex a.1.2), a.2) =
      ((b.1.1, leftIndex b.1.2), b.2) := family_injective hab
  have hq : a.1.1 = b.1.1 := congrArg (fun z => z.1.1) hh
  have hx : leftIndex a.1.2 = leftIndex b.1.2 := congrArg (fun z => z.1.2) hh
  have hy : a.2 = b.2 := congrArg (fun z : (Fin 9 × Left) × Shell.Index => z.2) hh
  have hc : a.1.2 = b.1.2 := hs (congrArg Subtype.val hx)
  exact Prod.ext (Prod.ext hq hc) hy

/-- Direct indexed product, using the supplied A word itself. -/
noncomputable def indexedU (c : Shell.Index) := (aw c).map move

theorem direct_injective (hs : Function.Injective signature) :
    Function.Injective (fun z : (Fin 9 × Shell.Index) × Shell.Index =>
      emit solved indexedU v w z.1.1 z.1.2 z.2) := by
  apply emit_injective_checker solved (by exact ⟨[], rfl⟩)
    indexedU v aw true action_inj Projection.edge (Projection.centre true)
    edge_stable centre_stable
  · intro t x
    exact a_fixed _ (wordAt_spec _ _).2.2 t
  · intro t y
    exact (b_fixed _ (wordAt_spec _ _).2.2 t).1
  · intro t y
    exact (b_fixed _ (wordAt_spec _ _).2.2 t).2
  · exact edge_sep
  · intro x x' h
    apply hs
    funext i
    by_cases hi : Projection.centre true i
    · simpa only [signature, if_pos hi, indexedU] using h i hi
    · simp only [signature, if_neg hi]

theorem direct_cost (q : Fin 9) (a b : Shell.Index) :
    legal (emit solved indexedU v w q a b) ∧
      within (emit solved indexedU v w q a b) 23 := by
  have hu : (indexedU a).length ≤ 11 := by
    simpa only [indexedU, aw, List.length_map] using (wordAt_spec a 0).1
  have hv : (v q).length ≤ 1 := by unfold v; split <;> simp
  have hw : (w b).length ≤ 11 := by
    simpa only [w, aw, List.length_map] using (wordAt_spec b 0).1
  have hf : ElevenBlocks.frame 0 = solved := by
    funext i
    exact (by decide +kernel : ∀ j, ElevenBlocks.frame 0 j = solved j) i
  simpa only [hf] using InterleavedProduct.solved 0 indexedU v w q a b 23 (by omega)

/-- Physical centre signature in terms of the certified shell permutation. -/
theorem signature_tip (c : Shell.Index) (i : Tip) :
    signature c (tipSite 2 i) = solved (tipSite 2 (Shell.perm c i)) := by
  have hi : ∀ j : Tip, Projection.centre true (tipSite 2 j) := by decide +kernel
  simp [signature, hi, aw, Algebra.tips, (wordAt_spec c 0).2.1]

theorem family_cost (q : Fin 9) (x : Left) (c : Shell.Index) :
    legal (emit solved u v w q x c) ∧ within (emit solved u v w q x c) 23 := by
  have hu : (u x).length ≤ 11 := by
    simpa only [u, aw, List.length_map] using (wordAt_spec (rep x) 0).1
  have hv : (v q).length ≤ 1 := by unfold v; split <;> simp
  have hw : (w c).length ≤ 11 := by
    simpa only [w, aw, List.length_map] using (wordAt_spec c 0).1
  have hf : ElevenBlocks.frame 0 = solved := by funext i; exact (by decide +kernel : ∀ j, ElevenBlocks.frame 0 j = solved j) i
  simpa only [hf] using InterleavedProduct.solved 0 u v w q x c 23 (by omega)

#print axioms family_injective
#print axioms family_cost
#print axioms direct_injective
#print axioms direct_cost
#print axioms indexed_injective
#print axioms signature_tip
end Fto.Construct23.IndependentPricedRuns
