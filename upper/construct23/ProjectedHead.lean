import BOrbitForest
import B03Predecessors

/-! A projected head followed by an arbitrary full physical B orbit.
    The finite guard refers only to the twelve selected center readings. -/
namespace Fto.Construct23.ProjectedHead
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.BOrbitKey Fto.Construct23.BOrbitForest Fto.Construct23.FullBPhysical
open Fto.Construct23.ArrivalUnion Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardSideCodec
open Fto.Construct23.B03Predecessors Fto.Construct23.SymmetryLegalTransfer

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

def frame : State := Orbit.frame 3
def selector : Symmetry.Index := (11,37)

def good (j : Site) : Prop := (45 ≤ j.val ∧ j.val < 51) ∨ 54 ≤ j.val
instance (j : Site) : Decidable (good j) := inferInstanceAs (Decidable ((_ ∧ _) ∨ _))

theorem step_good : ∀ m : Shift, ∀ j : Site, good j →
    good (src (bmove m) j) ∧ frame (src (bmove m) j) = frame j := by
  unfold good frame
  decide +kernel

theorem agree (u : List Shift) (s : State)
    (hs : ∀ j, good j → s j = frame j) :
    ∀ j, good j → run s (u.map bmove) j = frame j := by
  induction u generalizing s with
  | nil => exact hs
  | cons m u ih =>
    apply ih (step s (bmove m))
    intro j hj
    exact (hs _ (step_good m j hj).1).trans (step_good m j hj).2

/-- A head is accepted using only physical selected-site pullbacks.
    Repeated colors are allowed. -/
def fits (w : List Move) : Prop := ∀ i : Fin 12,
    good (pull (back w) (Symmetry.pos selector (slot false i))) ∧
    Symmetry.col selector (frame (pull (back w) (Symmetry.pos selector (slot false i)))) =
      (nativeSlices 12).colors i

noncomputable def point (w : List Move) (z : Shell.Index × Edge) : State :=
  Symmetry.act selector (run (atKey frame z) (back w))

theorem selected (w : List Move) (hw : fits w) (z : Shell.Index × Edge) :
    sliceMatch (nativeSlices 12) (point w z) := by
  intro i
  change Symmetry.col selector
    (run (atKey frame z) (back w) (Symmetry.pos selector (slot false i))) = _
  rw [read_pull]
  have ha := agree (wordAt z.1 z.2) frame (fun _ _ => rfl) _ (hw i).1
  exact (congrArg (Symmetry.col selector) ha).trans (hw i).2

private theorem frame_legal : legal frame := goal_legal ⟨3, rfl⟩

theorem cost (w : List Move) (z : Shell.Index × Edge) :
    legal (point w z) ∧ within (point w z) (w.length + 11) := by
  have hl : legal (run (atKey frame z) (back w)) :=
    legal_run (show legal (atKey frame z) from legal_run frame_legal _) _
  have hb : within (run (atKey frame z) (back w)) (w.length + 11) := by
    refine ⟨w ++ back ((wordAt z.1 z.2).map bmove), ?_, ?_⟩
    · rw [List.length_append, back_length, List.length_map]
      have := (wordAt_spec z.1 z.2).1
      omega
    · rw [run_append, undo_right]
      change goal (run (run frame ((wordAt z.1 z.2).map bmove))
        (back ((wordAt z.1 z.2).map bmove)))
      rw [ArrivalUnion.undo]
      exact ⟨3, rfl⟩
  exact ⟨(paired_transfer hl selector (w.length + 11)).1,
    Symmetry.expand (Symmetry.legal_labels hl) hb selector⟩

/-- Raw colors in the selected site's physical order, before relabeling. -/
def rawPalette (i : Fin 12) : Nat :=
  ([43,43,42,43,42,40,42,39,40,40,39,39] : List Nat).getD i.val 0

private theorem selector_fixed : ∀ i : Fin 12,
    Symmetry.pos selector (GuardSideCodec.slot false i) = GuardSideCodec.slot false i := by
  unfold selector GuardSideCodec.slot
  decide +kernel

private theorem rawPalette_col : ∀ i : Fin 12,
    Symmetry.col selector (rawPalette i) = (nativeSlices 12).colors i := by
  unfold selector rawPalette
  decide +kernel

private theorem rawPalette_bound : ∀ i : Fin 12, rawPalette i < 60 := by
  unfold rawPalette
  decide +kernel

/-- Charge the actual B word rather than the uniform diameter. This also
    admits longer heads when the chosen key has a cheaper realization. -/
theorem priced (w : List Move) (z : Shell.Index × Edge) (d : Nat)
    (hz : shortKey d z) :
    legal (point w z) ∧ within (point w z) (w.length + d) := by
  obtain ⟨u,hu,hc,he⟩ := hz
  have heq : run frame (u.map bmove) = atKey frame z := by
    unfold atKey
    apply (b_legal_key frame_legal).2
    exact ⟨hc.trans (wordAt_spec _ _).2.1.symm, he.trans (wordAt_spec _ _).2.2.symm⟩
  have hl : legal (run (atKey frame z) (back w)) :=
    legal_run (show legal (atKey frame z) from legal_run frame_legal _) _
  have hb : within (run (atKey frame z) (back w)) (w.length + d) := by
    refine ⟨w ++ back (u.map bmove), ?_, ?_⟩
    · rw [List.length_append, back_length, List.length_map]
      omega
    · rw [run_append, undo_right, ← heq, ArrivalUnion.undo]
      exact ⟨3, rfl⟩
  exact ⟨(paired_transfer hl selector (w.length + d)).1,
    Symmetry.expand (Symmetry.legal_labels hl) hb selector⟩

theorem priced_selected (w : List Move) (hw : fits w) (z : Shell.Index × Edge)
    (d : Nat) (hz : shortKey d z) (budget : w.length + d ≤ 21) :
    legal (point w z) ∧ sliceMatch (nativeSlices 12) (point w z) ∧
      within (point w z) 21 :=
  ⟨(priced w z d hz).1, selected w hw z, weaken (priced w z d hz).2 budget⟩

private theorem selector_pos_surj : Function.Surjective (Symmetry.pos selector) := by
  unfold Function.Surjective selector
  decide +kernel

private theorem selector_col_inj : ∀ a b : Site,
    Symmetry.col selector a.val = Symmetry.col selector b.val → a = b := by
  unfold selector
  decide +kernel

/-- Every accepted head must realize the exact raw twelve-site palette.
    In particular it must realize every two-color coarsening of it. -/
theorem fits_read (w : List Move) (hw : fits w) (i : Fin 12) :
    run frame (back w) (slot false i) = rawPalette i := by
  have hc := (hw i).2
  rw [← GuardPatternTransfer.read_pull frame (back w)
    (Symmetry.pos selector (GuardSideCodec.slot false i)), selector_fixed] at hc
  have he : Symmetry.col selector (run frame (back w) (slot false i)) =
      Symmetry.col selector (rawPalette i) := hc.trans (rawPalette_col i).symm
  have bd := Symmetry.legal_labels (legal_run frame_legal (back w)) (slot false i)
  exact congrArg Fin.val (selector_col_inj ⟨_, bd⟩ ⟨_, rawPalette_bound i⟩ he)

theorem fits_coarsened (f : Nat → Bool) (w : List Move) (hw : fits w) :
    ∀ i : Fin 12, f (run frame (back w) (slot false i)) = f (rawPalette i) :=
  fun i => congrArg f (fits_read w hw i)

theorem point_injective (w : List Move) : Function.Injective (point w) := by
  intro z z' h
  have hr : run (atKey frame z) (back w) = run (atKey frame z') (back w) := by
    funext i
    obtain ⟨j,hj⟩ := selector_pos_surj i
    have hc := congrFun h j
    change Symmetry.col selector (run (atKey frame z) (back w) (Symmetry.pos selector j)) =
      Symmetry.col selector (run (atKey frame z') (back w) (Symmetry.pos selector j)) at hc
    rw [hj] at hc
    have bd (z : Shell.Index × Edge) :=
      Symmetry.legal_labels (legal_run
        (show legal (atKey frame z) from legal_run frame_legal _) (back w))
    exact congrArg Fin.val (selector_col_inj
      ⟨_, bd z i⟩ ⟨_, bd z' i⟩ hc)
  have hh := congrArg (fun s => run s w) hr
  rw [undo_right, undo_right] at hh
  exact atKey_injective frame_legal hh

/-- Every accepted head gives 933,120 distinct legal framed states.
    The list is a specification and need not be materialized. -/
noncomputable def inventory (w : List Move) : List State :=
  (List.finRange 933120).map (fun i => point w (index i))

theorem inventory_nodup (w : List Move) : (inventory w).Nodup := by
  apply List.pairwise_map.mpr
  exact (List.nodup_finRange _).imp
    (fun h e => h (index_injective (point_injective w e)))

theorem inventory_length (w : List Move) : (inventory w).length = 933120 := by
  simp [inventory]

theorem inventory_spec (w : List Move) (hw : fits w) (t : State)
    (ht : t ∈ inventory w) :
    legal t ∧ sliceMatch (nativeSlices 12) t ∧ within t (w.length + 11) := by
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp ht
  exact ⟨(cost _ _).1, selected w hw _, (cost _ _).2⟩

/-- A five-turn head, found by searching the twelve-site projection. -/
def headWord : List Move := [13,9,13,9,10]

theorem head_fits : fits headWord := by
  unfold fits good headWord selector frame
  decide +kernel

theorem control (t : State) (ht : t ∈ inventory headWord) :
    legal t ∧ sliceMatch (nativeSlices 12) t ∧ within t 16 := by
  exact inventory_spec headWord head_fits t ht

#print axioms inventory_nodup
#print axioms inventory_spec
#print axioms control
end Fto.Construct23.ProjectedHead
