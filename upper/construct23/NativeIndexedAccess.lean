import NativeSliceLink

/-! Physical access to the indexed native fixed-trit certificate.
    Equality here is of all sixty sites, including repeated colours. -/
namespace Fto.Construct23.NativeIndexedAccess
open Fto Fto.Construct23.NativeSliceLink
open Fto.Construct23.WeakSliceFiber Fto.Construct23.WeakSliceCore

set_option maxRecDepth 100000
set_option maxHeartbeats 0

/-- The indexed endpoint has a physical cost in the native move model. -/
theorem core_bound (c : Shell.Index) :
    legal (nativeCore c) ∧ within (nativeCore c) 16 := by
  rw [nativeCore_eq]
  exact covered _ (middle_onB c)

/-- Charge an actual native access word before applying the fixed-trit
    certificate, allowing a goal-preserving paired change of frame.
    Equality is of complete physical states. -/
theorem core_access {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (c : Shell.Index)
    (matchState : Symmetry.act a (nativeRun s w) = nativeCore c) :
    within s (w.length + 16) := by
  rw [run_link] at matchState
  have h := (core_bound c).2
  rw [← matchState] at h
  have ht := (Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a 16).2 h
  exact prepend ht (by omega)

/-- The same rule for the complete indexed family of paired images. -/
theorem point_access {s : State} (w : List Move)
    (n : Fin 6635520) (matchState : nativeRun s w = nativePoint n) :
    within s (w.length + 16) := by
  rw [run_link, nativePoint_eq] at matchState
  have h := (covered _ (middle_onB
    (Fto.Construct23.SliceSignature.index n).2))
  have ht := Symmetry.expand (Symmetry.legal_labels h.1) h.2
    (Fto.Construct23.SliceSignature.index n).1
  change within (Fto.Construct23.SliceSignature.point n) 16 at ht
  rw [← matchState] at ht
  exact prepend ht (by omega)

/-- Seven or fewer charged native moves suffice to enter the 16-turn
    family and obtain the 23-turn bound. -/
theorem core_access_23 {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (c : Shell.Index) (hw : w.length ≤ 7)
    (matchState : Symmetry.act a (nativeRun s w) = nativeCore c) :
    within s 23 :=
  weaken (core_access hs w a c matchState) (by omega)

/-- The frozen export's first actual packed state occurs in the indexed
    family. This is a kernel statement about the complete state, not
    just the selected twelve sites or the B trit. -/
theorem sample_indexed : ∃ c : Shell.Index, nativeCore c = readSite sample := by
  obtain ⟨c, hc⟩ := complete_trit controlShifts rfl
  refine ⟨c, ?_⟩
  rw [nativeCore_eq]
  calc
    state (middle c) = state (controlShifts.map CheckerSideSwap.bmove) := hc
    _ = state controlMid := congrArg state control_moves
    _ = readSite sample := control_link

#print axioms core_bound
#print axioms core_access
#print axioms point_access
#print axioms core_access_23
#print axioms sample_indexed
end Fto.Construct23.NativeIndexedAccess
