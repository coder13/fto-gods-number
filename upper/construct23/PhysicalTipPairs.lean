import Fto.HA
import Fto.Fibre
import CheckerSideSwap

/-! The two corner stickers at each tip identify a physical tip on every
    legal state. This reduces a family freeness check to labelled actions. -/
namespace Fto.Construct23.PhysicalTipPairs
open Fto Fto.Algebra

def pair (s : State) (i : Tip) : Nat × Nat := (s (tipSite 0 i), s (tipSite 1 i))

theorem move_pairs : ∀ (m : Move) (i : Tip), ∃ j : Tip,
    src m (tipSite 0 i) = tipSite 0 j ∧ src m (tipSite 1 i) = tipSite 1 j := by
  decide +kernel

noncomputable def pullPair (m : Move) (i : Tip) : Tip :=
  Classical.choose (move_pairs m i)

theorem pullPair_spec (m : Move) (i : Tip) :
    src m (tipSite 0 i) = tipSite 0 (pullPair m i) ∧
    src m (tipSite 1 i) = tipSite 1 (pullPair m i) :=
  Classical.choose_spec (move_pairs m i)

theorem pullPair_injective (m : Move) : Function.Injective (pullPair m) := by
  have inv : ∀ (m : Move) (i : Site), src (inverse m) (src m i) = i := by
    decide +kernel
  have tip : Function.Injective (tipSite 0) := by
    have h : ∀ i j : Tip, tipSite 0 i = tipSite 0 j → i = j := by decide +kernel
    exact h
  intro i j h
  apply tip
  have e : src m (tipSite 0 i) = src m (tipSite 0 j) := by
    rw [(pullPair_spec m i).1, (pullPair_spec m j).1, h]
  exact (inv m _).symm.trans ((congrArg (src (inverse m)) e).trans (inv m _))

theorem pair_step (s : State) (m : Move) (i : Tip) :
    pair (step s m) i = pair s (pullPair m i) := by
  unfold pair step
  rw [(pullPair_spec m i).1, (pullPair_spec m i).2]

noncomputable def action : List Move → Tip → Tip
  | [], i => i
  | m :: w, i => pullPair m (action w i)

theorem pair_run (s : State) (w : List Move) (i : Tip) :
    pair (run s w) i = pair s (action w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change pair (run (step s m) w) i = _
    rw [ih, pair_step]
    rfl

theorem solved_injective : Function.Injective (pair solved) := by
  have h : ∀ i j : Tip, pair solved i = pair solved j → i = j := by decide +kernel
  exact h

theorem legal_injective {s : State} (hs : legal s) : Function.Injective (pair s) := by
  obtain ⟨w,rfl⟩ := hs
  intro i j h
  rw [pair_run, pair_run] at h
  have ai : ∀ w, Function.Injective (action w) := by
    intro v
    induction v with
    | nil => exact fun _ _ e => e
    | cons m v ih => exact (pullPair_injective m).comp ih
  exact ai w (solved_injective h)

/-- It suffices to distinguish the labelled tip actions of the right
    words. This works at any legal intermediate state. -/
theorem right_injective {Y : Type} (s : State) (hs : legal s) (w : Y → List Move)
    (hw : Function.Injective (fun y => action (w y))) :
    Function.Injective (fun y => run s (w y)) := by
  intro a b h
  apply hw
  funext i
  apply legal_injective hs
  rw [← pair_run, ← pair_run]
  exact congrArg (fun t => pair t i) h

theorem pullPair_move (m : Shift) (i : Tip) : pullPair (move m) i = turn m i := by
  have tip : Function.Injective (tipSite 0) := by
    have h : ∀ i j : Tip, tipSite 0 i = tipSite 0 j → i = j := by decide +kernel
    exact h
  apply tip
  exact ((pullPair_spec (move m) i).1).symm.trans (tip_move m 0 i)

theorem action_moves (w : List Shift) : action (w.map move) = cWord w := by
  induction w with
  | nil => rfl
  | cons m w ih =>
    funext i
    change pullPair (move m) (action (w.map move) i) = turn m (cWord w i)
    rw [pullPair_move, ih]

theorem right_shifts_injective {Y : Type} (s : State) (hs : legal s)
    (w : Y → List Shift) (hw : Function.Injective (fun y => cWord (w y))) :
    Function.Injective (fun y => run s ((w y).map move)) := by
  apply right_injective s hs (fun y => (w y).map move)
  intro a b h
  apply hw
  simpa only [action_moves] using h

/-- Equality of the tip action implies equality on all corner sites. -/
theorem action_corners (s : State) (u v : List Move)
    (h : action u = action v) : Fto.Fibre.sameCorners (run s u) (run s v) := by
  have cover : ∀ i : Site, i.val < 24 →
      ∃ j : Tip, i = tipSite 0 j ∨ i = tipSite 1 j := by decide +kernel
  intro i hi
  obtain ⟨j,hj | hj⟩ := cover i hi
  · subst i
    have e := (pair_run s u j).trans ((congrArg (pair s) (congrFun h j)).trans
      (pair_run s v j).symm)
    exact congrArg Prod.fst e
  · subst i
    have e := (pair_run s u j).trans ((congrArg (pair s) (congrFun h j)).trans
      (pair_run s v j).symm)
    exact congrArg Prod.snd e

/-- Distinct corner rows on the solved state suffice on every legal state.
    A corner-bank producer can check this once for the whole bank. -/
theorem right_from_solved {Y : Type} (s : State) (hs : legal s) (w : Y → List Move)
    (hw : ∀ a b, Fto.Fibre.sameCorners (run solved (w a)) (run solved (w b)) → a = b) :
    Function.Injective (fun y => run s (w y)) := by
  apply right_injective s hs w
  intro a b h
  exact hw a b (action_corners solved _ _ h)

open Fto.Construct23.CheckerSideSwap

/-- Relabel the paired tips for the opposite checkerboard. -/
def oppositeTip (i : Tip) : Tip :=
  ([3,7,2,0,10,5,9,1,8,6,4,11] : List Tip).getD i.val 0

theorem oppositeTip_injective : Function.Injective oppositeTip := by
  have h : ∀ i j : Tip, oppositeTip i = oppositeTip j → i = j := by decide +kernel
  exact h

theorem opposite_move (m : Shift) (i : Tip) :
    pullPair (bmove m) (oppositeTip i) = oppositeTip (turn m i) := by
  have tip : Function.Injective (tipSite 0) := by
    have h : ∀ i j : Tip, tipSite 0 i = tipSite 0 j → i = j := by decide +kernel
    exact h
  apply tip
  rw [← (pullPair_spec (bmove m) _).1]
  have h : ∀ (m : Shift) (i : Tip),
      src (bmove m) (tipSite 0 (oppositeTip i)) = tipSite 0 (oppositeTip (turn m i)) := by
    decide +kernel
  exact h m i

theorem opposite_action (w : List Shift) (i : Tip) :
    action (w.map bmove) (oppositeTip i) = oppositeTip (cWord w i) := by
  induction w with
  | nil => rfl
  | cons m w ih =>
    change pullPair (bmove m) (action (w.map bmove) (oppositeTip i)) = _
    rw [ih, opposite_move]
    rfl

theorem right_bshifts_injective {Y : Type} (s : State) (hs : legal s)
    (w : Y → List Shift) (hw : Function.Injective (fun y => cWord (w y))) :
    Function.Injective (fun y => run s ((w y).map bmove)) := by
  apply right_injective s hs (fun y => (w y).map bmove)
  intro a b h
  apply hw
  funext i
  apply oppositeTip_injective
  simpa only [opposite_action] using congrFun h (oppositeTip i)

#print axioms legal_injective
#print axioms right_injective
end Fto.Construct23.PhysicalTipPairs
