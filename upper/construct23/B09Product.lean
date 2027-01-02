import BOrbitForest
import B03SelectedMultiplicity

/-! A charged physical family obtained by varying the final B run of the
    B09 entrance. The named slice is fixed under one paired transport. -/
namespace Fto.Construct23.B09Product
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.BOrbitKey Fto.Construct23.BOrbitForest Fto.Construct23.FullBPhysical
open Fto.Construct23.B03Predecessors
open Fto.Construct23.ArrivalUnion Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardSideCodec
open Fto.Construct23.Guard220Layers Fto.Construct23.SymmetryLegalTransfer

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

/-- Independent choices of three physical segments in the B09 head. -/
def headWord (h : Fin 16) : List Move :=
  [6,5,6,8,11,5] ++
    (if h.val / 8 = 0 then [7,12] else [12,7]) ++ [0] ++
    (if h.val / 4 % 2 = 0 then [6,11] else [11,6]) ++ [8] ++
    ((#[[4,6], [6,4], [12,6,12], [14,4,14]] : Array (List Move)).getD (h.val % 4) []) ++
    [10,0]
def frame : State := Orbit.frame 3
def selector : Symmetry.Index := (11,37)
noncomputable def raw (h : Fin 16) (z : Shell.Index × Edge) : State := run (atKey frame z) (back (headWord h))
noncomputable def point (h : Fin 16) (z : Shell.Index × Edge) : State := Symmetry.act selector (raw h z)

private def good (j : Site) : Prop := (45 ≤ j.val ∧ j.val < 51) ∨ 54 ≤ j.val
private instance (j : Site) : Decidable (good j) := inferInstanceAs (Decidable ((_ ∧ _) ∨ _))

private theorem step_good : ∀ m : Shift, ∀ j : Site, good j →
    good (src (bmove m) j) ∧ frame (src (bmove m) j) = frame j := by
  unfold good frame
  decide +kernel

private theorem agree (u : List Shift) (s : State)
    (hs : ∀ j, good j → s j = frame j) :
    ∀ j, good j → run s (u.map bmove) j = frame j := by
  induction u generalizing s with
  | nil => exact hs
  | cons m u ih =>
    apply ih (step s (bmove m))
    intro j hj
    exact (hs _ (step_good m j hj).1).trans (step_good m j hj).2

private theorem selector_sites : ∀ (h : Fin 16) (i : Fin 12),
    good (pull (back (headWord h)) (Symmetry.pos selector (slot false i))) := by
  unfold good headWord selector
  decide +kernel

private theorem selector_colors : ∀ (h : Fin 16) (i : Fin 12),
    Symmetry.col selector
      (frame (pull (back (headWord h)) (Symmetry.pos selector (slot false i)))) =
    (nativeSlices 12).colors i := by
  unfold frame headWord selector
  decide +kernel

theorem selected (h : Fin 16) (z : Shell.Index × Edge) :
    sliceMatch (nativeSlices 12) (point h z) := by
  intro i
  change Symmetry.col selector
    (run (atKey frame z) (back (headWord h)) (Symmetry.pos selector (slot false i))) = _
  rw [read_pull]
  have ha := agree (wordAt z.1 z.2) frame (fun _ _ => rfl) _ (selector_sites h i)
  exact (congrArg (Symmetry.col selector) ha).trans (selector_colors h i)

private theorem frame_legal : legal frame := goal_legal ⟨3, rfl⟩

theorem raw_cost (h : Fin 16) (z : Shell.Index × Edge) (d : Nat) (hz : shortKey d z) :
    legal (raw h z) ∧ within (raw h z) ((headWord h).length + d) := by
  obtain ⟨u,hu,hc,he⟩ := hz
  have heq : run frame (u.map bmove) = atKey frame z := by
    unfold atKey
    apply (b_legal_key frame_legal).2
    exact ⟨hc.trans (wordAt_spec _ _).2.1.symm, he.trans (wordAt_spec _ _).2.2.symm⟩
  have hl : legal (raw h z) := legal_run
    (show legal (atKey frame z) from legal_run frame_legal _) _
  refine ⟨hl, headWord h ++ back (u.map bmove), ?_, ?_⟩
  · rw [List.length_append, back_length, List.length_map]
    omega
  · unfold raw
    rw [run_append, undo_right, ← heq, ArrivalUnion.undo]
    exact ⟨3, rfl⟩

theorem cost (h : Fin 16) (z : Shell.Index × Edge) (d : Nat) (hz : shortKey d z) :
    legal (point h z) ∧ within (point h z) ((headWord h).length + d) := by
  obtain ⟨hl,hw⟩ := raw_cost h z d hz
  obtain ⟨hl',hb⟩ := paired_transfer hl selector ((headWord h).length + d)
  -- The reverse symmetry transports a bound in either direction.
  exact ⟨hl', Symmetry.expand (Symmetry.legal_labels hl) hw selector⟩

private theorem selector_pos_surj : Function.Surjective (Symmetry.pos selector) := by
  unfold Function.Surjective selector
  decide +kernel

private theorem selector_col_inj : ∀ a b : Site,
    Symmetry.col selector a.val = Symmetry.col selector b.val → a = b := by
  unfold selector
  decide +kernel

theorem point_injective (k : Fin 16) : Function.Injective (point k) := by
  intro z z' h
  have hr : raw k z = raw k z' := by
    funext i
    obtain ⟨j,hj⟩ := selector_pos_surj i
    have hc := congrFun h j
    change Symmetry.col selector (raw k z (Symmetry.pos selector j)) =
      Symmetry.col selector (raw k z' (Symmetry.pos selector j)) at hc
    rw [hj] at hc
    have bounded_raw (z : Shell.Index × Edge) : ∀ i, raw k z i < 60 := by
      exact Symmetry.legal_labels (legal_run (legal_run frame_legal _) _)
    have hi := selector_col_inj ⟨_, bounded_raw z i⟩ ⟨_, bounded_raw z' i⟩ hc
    exact congrArg Fin.val hi
  have hh := congrArg (fun s => run s (headWord k)) hr
  simp only [raw, undo_right] at hh
  exact atKey_injective frame_legal hh

theorem family (h : Fin 16) (z : Shell.Index × Edge) (d : Nat)
    (hz : shortKey d z) (budget : (headWord h).length + d ≤ 21) :
    legal (point h z) ∧ sliceMatch (nativeSlices 12) (point h z) ∧ within (point h z) 21 :=
  ⟨(cost h z d hz).1, selected h z, weaken (cost h z d hz).2 budget⟩

theorem short_heads (h : Fin 16) (hh : (headWord h).length ≤ 16)
    (z : Shell.Index × Edge) (hz : shortKey 5 z) :
    within (point h z) 21 := weaken (cost h z 5 hz).2 (by omega)

/-- One of the earlier five selected representatives is already in this
    family. The explicit four-turn word prevents counting it twice. -/
def overlapWord : List Shift := [2,3,5,3]

private theorem overlap_replay :
    Symmetry.act selector (run (run frame (overlapWord.map bmove)) (back (headWord 10))) =
      B03SupplyOutside.chosenTarget (B03SelectedMultiplicity.representative 2) := by
  funext i
  exact (by decide +kernel : ∀ i : Site,
    Symmetry.act selector (run (run frame (overlapWord.map bmove)) (back (headWord 10))) i =
      B03SupplyOutside.chosenTarget (B03SelectedMultiplicity.representative 2) i) i

theorem overlap_exists : ∃ z, shortKey 4 z ∧
    point 10 z = B03SupplyOutside.chosenTarget (B03SelectedMultiplicity.representative 2) := by
  obtain ⟨c,hc⟩ := Shell.represented HA.valid overlapWord
  let e := eWord overlapWord
  have heq : run frame (overlapWord.map bmove) = atKey frame (c,e) := by
    unfold atKey
    apply (b_legal_key frame_legal).2
    exact ⟨hc.symm.trans (wordAt_spec c e).2.1.symm,
      (wordAt_spec c e).2.2.symm⟩
  refine ⟨(c,e), ⟨overlapWord, by decide, hc.symm, rfl⟩, ?_⟩
  change Symmetry.act selector (run (atKey frame (c,e)) (back (headWord 10))) = _
  rw [← heq]
  exact overlap_replay

#print axioms family
#print axioms point_injective
end Fto.Construct23.B09Product
