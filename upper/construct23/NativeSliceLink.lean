import PiNativeBridge
import SliceSignature

/-! Link the native serialization to the fixed-trit physical certificate.
    Pi supplied the primitive-model bridge. The sample below is the first
    state and word of the frozen native slice-6 export. -/
namespace Fto.Construct23.NativeSliceLink
open Fto Fto.Construct23.WeakSliceFiber Fto.Construct23.WeakSliceCore
open Fto.Construct23.ElevenBlocks

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def nativeStep (s : State) (m : Move) : State := fun i =>
  s (Fin.ofNat 60 (readSite (PiNativeBridge.nm m.val) i))

def nativeRun (s : State) (w : List Move) : State := w.foldl nativeStep s

def nativeFrame (r : Fin 12) : State := fun i =>
  readSite (PiNativeBridge.ns 0)
    (Fin.ofNat 60 (readSite (PiNativeBridge.nr r.val) i))

theorem step_link (s : State) (m : Move) : nativeStep s m = step s m := by
  unfold nativeStep step src
  rw [PiNativeBridge.moves_eq m]

theorem run_link (s : State) (w : List Move) : nativeRun s w = run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change nativeRun (nativeStep s m) w = run (step s m) w
    rw [step_link, ih]

theorem frame_link (r : Fin 12) : nativeFrame r = frame r := by
  unfold nativeFrame frame solved
  rw [PiNativeBridge.initial_eq, PiNativeBridge.rotations_eq r]

/-- The first line of global-checker-unseamed-slice6.tsv.gz, packed
    little-endian by site. -/
def sample : Nat :=
  0x2a2a2b2b2b282424242a28282727272525252626262929291d191a1f18231b22211c1e20060003050605070201070503020701040401030004000602

def sampleWord : List Move := [1,4,3,4,11,4,3,4,11,0,13,2,0]

theorem sample_link : nativeSample = readSite sample := by
  funext i
  have h : ∀ j : Site, nativeSample j = readSite sample j := by decide +kernel
  exact h i

theorem control_link : state controlMid = readSite sample :=
  control_replay.trans sample_link

theorem sample_solved : nativeRun (readSite sample) sampleWord = nativeFrame 1 := by
  funext i
  have h : ∀ j : Site, nativeRun (readSite sample) sampleWord j = nativeFrame 1 j := by
    decide +kernel
  exact h i

theorem sample_bound : legal (readSite sample) ∧ within (readSite sample) 13 := by
  rw [← control_link]
  refine ⟨(WeakSliceFiber.covered controlMid control_onB).1,
    sampleWord, by decide, ?_⟩
  rw [control_link, ← run_link, sample_solved, frame_link]
  exact frame_goal 1

/-- All native-model B-word endpoints satisfying the literal slice
    have a charged physical certificate. No per-state native enumeration
    is assumed. -/
theorem native_endpoint (v : List Fto.Algebra.Shift)
    (h : inSlice (nativeRun (nativeFrame 1) (head ++ (v.map
      Fto.Construct23.CheckerSideSwap.bmove ++ tail)))) :
    legal (nativeRun (nativeFrame 1) (head ++ (v.map
      Fto.Construct23.CheckerSideSwap.bmove ++ tail))) ∧
      within (nativeRun (nativeFrame 1) (head ++ (v.map
        Fto.Construct23.CheckerSideSwap.bmove ++ tail))) 16 := by
  rw [run_link, frame_link] at h ⊢
  exact Fto.Construct23.SliceTrits.slice_bound v h

/-- The full indexed physical family in the native move/frame model.
    Its equality to the Lean family is derived for every index, without
    replaying the 11,520 cores individually. -/
noncomputable def nativeCore (c : Shell.Index) : State :=
  nativeRun (nativeFrame 1) (head ++ (middle c ++ tail))

theorem nativeCore_eq (c : Shell.Index) : nativeCore c = state (middle c) := by
  unfold nativeCore
  rw [run_link, frame_link]
  rfl

noncomputable def nativePoint (n : Fin 6635520) : State :=
  Symmetry.act (Fto.Construct23.SliceSignature.index n).1
    (nativeCore (Fto.Construct23.SliceSignature.index n).2)

theorem nativePoint_eq :
    nativePoint = Fto.Construct23.SliceSignature.point := by
  funext n
  unfold nativePoint Fto.Construct23.SliceSignature.point
  rw [nativeCore_eq]

theorem native_family :
    (((List.finRange 6635520).map nativePoint).Nodup ∧
      ((List.finRange 6635520).map nativePoint).length = 6635520) ∧
      ∀ s ∈ (List.finRange 6635520).map nativePoint, legal s ∧ within s 16 := by
  rw [nativePoint_eq]
  exact Fto.Construct23.SliceSignature.concrete

#print axioms step_link
#print axioms run_link
#print axioms frame_link
#print axioms control_link
#print axioms sample_bound
#print axioms native_endpoint
#print axioms nativeCore_eq
#print axioms native_family
end Fto.Construct23.NativeSliceLink
