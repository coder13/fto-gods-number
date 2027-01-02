import WeakSliceFiber
import ChargedSegments
import FingerprintVerified

/-! Instantiate the slice-6 control with every labelled B corner core at
    the same B trit. The key and physical action are kernel linked. -/
namespace Fto.Construct23.WeakSliceCore
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion
open Fto.Construct23.WeakSliceFiber
open Fto.Construct23.FingerprintFinite Fto.Construct23.FingerprintOrdering

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def controlShifts : List Shift := [0,5,4,5,0,5,4,5]
theorem control_moves : controlShifts.map bmove = controlMid := by decide +kernel

def bRing (f : Fin 4) (i : Fin 3) : Site := Orbit.pos 5 (ringSite 1 f i)
def bTip (r : Fin 3) (i : Tip) : Site := Orbit.pos 5 (tipSite r i)

private theorem ring_step : ∀ (m : Shift) (f : Fin 4) (i : Fin 3),
    src (bmove m) (bRing f i) = bRing f (i + delta m f) := by decide +kernel

private theorem tip_step : ∀ (m : Shift) (r : Fin 3) (i : Tip),
    src (bmove m) (bTip r i) = bTip r (turn m i) := by decide +kernel

private theorem ring_cover : ∀ j : Fin 12, ∃ f : Fin 4, ∃ i : Fin 3, slot j = bRing f i := by
  decide +kernel

private theorem tail_slot : ∀ j : Fin 12, ∃ k : Fin 12, pull tail (slot j) = slot k := by decide +kernel

theorem rings (w : List Shift) (s : State) (f : Fin 4) (i : Fin 3) :
    run s (w.map bmove) (bRing f i) = s (bRing f (i + offset (eWord w) f)) := by
  induction w generalizing s i with
  | nil => simp [eWord, offset_zero, run]
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) _ = _
    rw [ih, step, ring_step, eWord, offset_shift, tri_assoc]

theorem tips (w : List Shift) (s : State) (r : Fin 3) (i : Tip) :
    run s (w.map bmove) (bTip r i) = s (bTip r (cWord w i)) := by
  induction w generalizing s i with
  | nil => rfl
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) _ = _
    rw [ih]
    exact congrArg s (tip_step m r _)

private theorem hit (c : Shell.Index) (e : Edge) :
    (Shell.reach c).testBit (Shell.addr 11 e) = true := by
  rw [Shell.reach, Nat.testBit_or, Bool.or_eq_true]
  exact Or.inr ((by decide +kernel : ∀ e : Edge,
    (((2^81-1) <<< 891) : Nat).testBit (Shell.addr 11 e) = true) e)

noncomputable def word (c : Shell.Index) : List Shift :=
  Classical.choose (priced 11 (by decide) c (eWord controlShifts) (hit c _))

theorem word_spec (c : Shell.Index) :
    (word c).length ≤ 11 ∧ cWord (word c) = Shell.perm c ∧
      eWord (word c) = eWord controlShifts :=
  Classical.choose_spec (priced 11 (by decide) c _ (hit c _))

noncomputable def middle (c : Shell.Index) : List Move := (word c).map bmove

theorem middle_onB (c : Shell.Index) : ∀ m ∈ middle c, onB m := by
  intro m hm
  obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
  exact bmove_onB k

theorem middle_slice (c : Shell.Index) : inSlice (state (middle c)) := by
  intro j
  obtain ⟨f,i,hi⟩ := ring_cover j
  have eq (k : Fin 12) : run (run (frame 1) head) (middle c) (slot k) =
      run (run (frame 1) head) controlMid (slot k) := by
    obtain ⟨f,i,hi⟩ := ring_cover k
    unfold middle
    rw [← control_moves, hi, rings, rings, (word_spec c).2.2]
  obtain ⟨k,hk⟩ := tail_slot j
  have h := control_slice j
  change run (frame 1) (head ++ (middle c ++ tail)) (slot j) = color j
  change run (frame 1) (head ++ (controlMid ++ tail)) (slot j) = color j at h
  rw [run_append, run_append, read_pull, hk, eq k]
  rw [run_append, run_append, read_pull, hk] at h
  exact h

private theorem source_unique : ∀ i j : Tip,
    (∀ r : Fin 3, run (frame 1) head (bTip r i) =
      run (frame 1) head (bTip r j)) → i = j := by
  decide +kernel

theorem middle_injective :
    Function.Injective (fun c => run (run (frame 1) head) (middle c)) := by
  intro c d eq
  have h : cWord (word c) = cWord (word d) := by
    funext i
    apply source_unique
    intro r
    have e := congrFun eq (bTip r i)
    change run _ ((word c).map bmove) _ = run _ ((word d).map bmove) _ at e
    rw [tips, tips] at e
    exact e
  apply key_injective
  change key (Shell.perm c) = key (Shell.perm d)
  rw [← (word_spec c).2.1, ← (word_spec d).2.1, h]

/-- Every B word with the selected trit has the same full endpoint as
    one of the indexed cores. This is an exact coverage statement for this
    entrance and exit, independent of any native catalogue. -/
theorem complete_trit (w : List Shift) (he : eWord w = eWord controlShifts) :
    ∃ c : Shell.Index, state (middle c) = state (w.map bmove) := by
  obtain ⟨c,hc⟩ := Shell.represented HA.valid w
  refine ⟨c, ?_⟩
  have eq := same_run ((word_spec c).2.1.trans hc)
    ((word_spec c).2.2.trans he.symm)
    (run (frame 1) head) (bounded_run _ (frame_bounded 1) head)
  unfold state
  rw [run_append, run_append, run_append, run_append]
  exact congrArg (fun s => run s tail) eq

/-- Conversely, the indexed family has precisely the selected B trit. -/
theorem middle_trit (c : Shell.Index) :
    eWord (word c) = eWord controlShifts := (word_spec c).2.2

/-- All 11,520 distinct legal states lie in the actual selected slice.
    The cost is 4 + 11 + 1. -/
theorem concrete :
    (((List.finRange 11520).map (fun c => state (middle c))).Nodup ∧
      ((List.finRange 11520).map (fun c => state (middle c))).length = 11520) ∧
      ∀ s ∈ (List.finRange 11520).map (fun c => state (middle c)),
        legal s ∧ inSlice s ∧ within s 16 :=
  WeakSliceFiber.family _ (List.nodup_finRange _) middle middle_onB
    (by
      intro c j
      -- The tail fixes the selected sites. B-ring pullbacks depend only on the trits.
      obtain ⟨k,hk⟩ := tail_slot j
      rw [hk]
      obtain ⟨f,i,hi⟩ := ring_cover k
      rw [hi]
      -- Use equality of physical reads through the ring action in a
      -- separating state to recover the pullback itself.
      have hp : ∀ s, run s (middle c) (bRing f i) =
          run s controlMid (bRing f i) := by
        intro s
        unfold middle
        rw [← control_moves, rings, rings, (word_spec c).2.2]
      exact hp (fun i => i.val) |> fun e => Fin.ext (by
        simpa only [read_pull] using e))
    middle_injective

/-- Transport the entire physical fiber through a charged access path.
    The named-slice predicate alone is insufficient for this theorem. -/
theorem after_access {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (c : Shell.Index)
    (matchState : Symmetry.act a (run s w) = state (middle c)) :
    within s (w.length + 16) := by
  have h := (WeakSliceFiber.covered (middle c) (middle_onB c)).2
  rw [← matchState] at h
  exact prepend ((Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a 16).2 h) (by omega)

/-- The concrete family is an instance of the general charged-segment
    certificate, with the fixed exit charged separately. -/
noncomputable def segment (c : Shell.Index) : ChargedSegments.Segment :=
  ⟨true, word c, c, eWord controlShifts, 11, by decide, hit c _,
    (word_spec c).2.1, (word_spec c).2.2⟩

theorem segment_endpoint (c : Shell.Index) :
    run (frame 1) (head ++ ChargedSegments.raw [segment c] ++ tail) =
      state (middle c) := by
  have e : ChargedSegments.raw [segment c] = middle c := by
    change (word c).map bmove ++ [] = (word c).map bmove
    exact List.append_nil _
  rw [e]
  rfl

theorem segment_certified (c : Shell.Index) :
    legal (state (middle c)) ∧ within (state (middle c)) 16 := by
  have budget : head.length + ChargedSegments.cost [segment c] + tail.length ≤ 16 := by
    change 4 + 11 + 1 ≤ 16
    decide
  have h := ChargedSegments.covered_with_exit 1 head tail [segment c] 16 budget
  rw [segment_endpoint] at h
  exact h

#print axioms segment_certified
#print axioms after_access
#print axioms complete_trit
#print axioms concrete
end Fto.Construct23.WeakSliceCore
