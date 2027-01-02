import ArrivalUnion

/-! Physical cut used by the corrected charged-opening screen. -/
namespace Fto.Construct23.CheckerFaceConvention
open Fto

def sites : List Site :=
  [24,25,26,27,28,29,30,31,32,33,34,35,45,46,47,48,49,50,54,55,56,57,58,59]
def zone (i : Fin 24) : Site := sites.getD i.val 0
def pull (m : Move) (i : Fin 24) : Fin 24 :=
  Fin.ofNat 24 (sites.idxOf (src m (zone i)))

theorem pull_spec : ∀ m : Move, ∀ i : Fin 24, zone (pull m i) = src m (zone i) := by
  decide +kernel

def cut (s : State) : Fin 24 → Nat := fun i => s (zone i)
def cutStep (s : Fin 24 → Nat) (m : Move) : Fin 24 → Nat := fun i => s (pull m i)
def cutRun (s : Fin 24 → Nat) (w : List Move) := w.foldl cutStep s

theorem cut_step (s : State) (m : Move) :
    cut (step s m) = cutStep (cut s) m := by
  funext i
  exact congrArg s (pull_spec m i).symm

theorem cut_run (s : State) (w : List Move) :
    cut (run s w) = cutRun (cut s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change cut (run (step s m) w) = cutRun (cutStep (cut s) m) w
    rw [ih, cut_step]

/-- Equality of cut actions is sufficient for the cut gate alone. -/
theorem cut_gate (s : State) (u v : List Move)
    (h : cutRun (cut s) u = cutRun (cut s) v) :
    cut (run s u) = cut (run s v) := by
  rw [cut_run, cut_run, h]

def faceA : Fin 4 → Move := fun i => ([0,1,2,5] : List Move).getD i.val 0
def opposite : Fin 4 → Move := fun i => ([7,6,3,4] : List Move).getD i.val 0

/-- Signed opposite-face turns commute on every physical site. -/
theorem opposite_sites : ∀ j : Fin 4, ∀ u v : Bool, ∀ i : Site,
    src (if u then faceA j else inverse (faceA j))
      (src (if v then opposite j else inverse (opposite j)) i) =
    src (if v then opposite j else inverse (opposite j))
      (src (if u then faceA j else inverse (faceA j)) i) := by
  decide +kernel

theorem cutRun_append (s : Fin 24 → Nat) (u v : List Move) :
    cutRun s (u ++ v) = cutRun (cutRun s u) v := List.foldl_append

theorem cutStep_inverse (s : Fin 24 → Nat) (m : Move) :
    cutStep (cutStep s m) (inverse m) = s := by
  have h : ∀ m : Move, ∀ i : Fin 24, pull m (pull (inverse m) i) = i := by
    decide +kernel
  funext i
  exact congrArg s (h m i)

theorem cutUndo (s : Fin 24 → Nat) (w : List Move) :
    cutRun (cutRun s w) (Fto.Construct23.ArrivalUnion.back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change cutRun (cutRun (cutStep s m) w)
      (Fto.Construct23.ArrivalUnion.back w ++ [inverse m]) = s
    rw [cutRun_append, ih]
    exact cutStep_inverse s m

theorem cutRun_injective (w : List Move) :
    Function.Injective (fun s : Fin 24 → Nat => cutRun s w) := by
  intro s t h
  have e := congrArg (fun x => cutRun x (Fto.Construct23.ArrivalUnion.back w)) h
  simpa only [cutUndo] using e

def frameState (r : Fin 12) : State := fun i =>
  solved (Fin.ofNat 60 (readSite (frameRow r.val) i))

theorem frame_move_changes (r : Fin 12) (m : Move) :
    cut (step (frameState r) m) ≠ cut (frameState r) := by
  have h : ∀ r : Fin 12, ∀ m : Move, ∃ i : Fin 24,
      frameState r (src m (zone i)) ≠ frameState r (zone i) := by
    decide +kernel
  obtain ⟨i,hi⟩ := h r m
  intro he
  exact hi (congrFun he i)

/-- Once the shifted suffix is proved equivalent to the original suffix,
    a nonempty opening cannot pass the exact cut gate in a goal frame.
    This also excludes equality of the actual coloured cut. -/
theorem opening_fails (r : Fin 12) (m : Move) (w : List Move) :
    cut (run (frameState r) (m :: w)) ≠ cut (run (frameState r) w) := by
  intro h
  rw [cut_run, cut_run] at h
  change cutRun (cutStep (cut (frameState r)) m) w =
    cutRun (cut (frameState r)) w at h
  rw [← cut_step] at h
  exact frame_move_changes r m (cutRun_injective w h)

/-- A shifted suffix with the same cut action cannot compensate for
    the charged opening. The universal suffix equality is a separate
    premise, established by commuting each permitted opposite-face shift. -/
theorem shifted_opening_fails (r : Fin 12) (m : Move) (old shifted : List Move)
    (same : ∀ s, cutRun s shifted = cutRun s old) :
    cutRun (cut (frameState r)) (m :: shifted) ≠ cutRun (cut (frameState r)) old := by
  intro h
  change cutRun (cutStep (cut (frameState r)) m) shifted =
    cutRun (cut (frameState r)) old at h
  rw [same] at h
  have he := cutRun_injective old h
  apply frame_move_changes r m
  rwa [cut_step]

#print axioms cut_run
#print axioms cut_gate
#print axioms opposite_sites
#print axioms opening_fails
#print axioms shifted_opening_fails
end Fto.Construct23.CheckerFaceConvention
