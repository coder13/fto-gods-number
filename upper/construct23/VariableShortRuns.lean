import IndependentPricedRuns

/-! A priced three-segment family using the radius-ten shell and all
    physically distinct edge readings of B words of length at most three. -/
namespace Fto.Construct23.VariableShortRuns
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.InterleavedProduct Fto.Construct23.IndependentPricedRuns

def Short := {c : Shell.Index // (Shell.reach c).testBit (Shell.addr 10 0) = true}
noncomputable def word (c : Short) : List Shift :=
  Classical.choose (priced 10 (by decide) c.val 0 c.property)
theorem word_spec (c : Short) : (word c).length ≤ 10 ∧
    cWord (word c) = Shell.perm c.val ∧ eWord (word c) = 0 :=
  Classical.choose_spec (priced 10 (by decide) c.val 0 c.property)

noncomputable def csig (c : Short) : State := fun i =>
  if Projection.centre true i then run solved ((word c).map move) i else 0
def Left := {s : State // ∃ c : Short, csig c = s}
noncomputable def cr (x : Left) : Short := Classical.choose x.property
theorem cr_spec (x : Left) : csig (cr x) = x.val := Classical.choose_spec x.property

noncomputable def esig (w : List Shift) : State := fun i =>
  if Projection.edge i then run solved (w.map bmove) i else 0
def Middle := {s : State // ∃ w : List Shift, w.length ≤ 3 ∧ esig w = s}
noncomputable def mr (q : Middle) : List Shift := Classical.choose q.property
theorem mr_spec (q : Middle) : (mr q).length ≤ 3 ∧ esig (mr q) = q.val :=
  Classical.choose_spec q.property

noncomputable def u (x : Left) := (word (cr x)).map move
noncomputable def v (q : Middle) := (mr q).map bmove
noncomputable def w (c : Short) := (word c).map bmove

/-- The short certificate's visible signature is independent of the chosen
    word realizing its shell index. -/
theorem csig_tip (c : Short) (i : Tip) :
    csig c (tipSite 2 i) = solved (tipSite 2 (Shell.perm c.val i)) := by
  have hi : ∀ j : Tip, Projection.centre true (tipSite 2 j) := by decide +kernel
  simp [csig, hi, Algebra.tips, (word_spec c).2.1]


theorem action_inj : Function.Injective (fun c : Short => cWord (word c)) := by
  intro a b h
  apply Subtype.ext
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Shell.perm a.val) =
    Fto.Construct23.FingerprintFinite.key (Shell.perm b.val)
  rw [← (word_spec a).2.1, ← (word_spec b).2.1]
  exact congrArg Fto.Construct23.FingerprintFinite.key h

theorem left_sep (x y : Left)
    (h : agree (Projection.centre true) (run solved (u x)) (run solved (u y))) :
    x = y := by
  apply Subtype.ext
  rw [← cr_spec x, ← cr_spec y]
  funext i
  by_cases hi : Projection.centre true i
  · simpa [csig, hi, u] using h i hi
  · simp [csig, hi]

theorem middle_sep (x y : Middle)
    (h : agree Projection.edge (run solved (v x)) (run solved (v y))) :
    x = y := by
  apply Subtype.ext
  rw [← (mr_spec x).2, ← (mr_spec y).2]
  funext i
  by_cases hi : Projection.edge i
  · simpa [esig, hi, v] using h i hi
  · simp [esig, hi]

theorem family_injective :
    Function.Injective (fun z : (Middle × Left) × Short =>
      emit solved u v w z.1.1 z.1.2 z.2) := by
  apply emit_injective_checker solved (by exact ⟨[], rfl⟩)
    u v word true action_inj Projection.edge (Projection.centre true)
    edge_stable centre_stable
  · intro t x
    exact a_fixed _ (word_spec (cr x)).2.2 t
  · intro t y
    exact (b_fixed _ (word_spec y).2.2 t).1
  · intro t y
    exact (b_fixed _ (word_spec y).2.2 t).2
  · exact middle_sep
  · exact left_sep

theorem family_cost (q : Middle) (x : Left) (c : Short) :
    legal (emit solved u v w q x c) ∧ within (emit solved u v w q x c) 23 := by
  have hu : (u x).length ≤ 10 := by
    simpa only [u, List.length_map] using (word_spec (cr x)).1
  have hv : (v q).length ≤ 3 := by
    simpa only [v, List.length_map] using (mr_spec q).1
  have hw : (w c).length ≤ 10 := by
    simpa only [w, List.length_map] using (word_spec c).1
  have hf : ElevenBlocks.frame 0 = solved := by
    funext i
    exact (by decide +kernel : ∀ j, ElevenBlocks.frame 0 j = solved j) i
  simpa only [hf] using InterleavedProduct.solved 0 u v w q x c 23 (by omega)

#print axioms csig_tip
#print axioms family_injective
#print axioms family_cost
end Fto.Construct23.VariableShortRuns
