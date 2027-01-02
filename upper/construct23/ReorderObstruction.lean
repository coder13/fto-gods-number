import SelectedEightCore

/-! A physical obstruction to moving a zero-trit B core past the selected
    alternating suffix. It tests the joint corner/centre reading, not just
    the edges. This does not exclude other low-head entrances. -/
namespace Fto.Construct23.ReorderObstruction
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.WeakSliceCore (bTip tips)
open Fto.Construct23.SelectedEightCore (suffix)

def loop : List Shift := [1,0,5,4]

def target (i : Fin 4) : State :=
  run (run solved (loop.map bmove)) (suffix i)

theorem loop_zero : eWord loop = 0 := by decide +kernel

/-- The paired readings on a B orbit must occur together in the entrance.
    The same labelled permutation acts on both copies of the tip index. -/
theorem paired_read (s : State) (w : List Shift) (k : Tip) :
    (run s (w.map bmove) (bTip 0 k), run s (w.map bmove) (bTip 2 k)) =
      (s (bTip 0 (cWord w k)), s (bTip 2 (cWord w k))) := by
  rw [WeakSliceCore.tips,WeakSliceCore.tips]

/-- Each selected suffix has a missing paired reading after the loop is
    moved to its right. This is a finite physical-site check. -/
theorem missing_pair (i : Fin 4) :
    ∃ k : Tip, ∀ j : Tip,
      (run solved (suffix i) (bTip 0 j), run solved (suffix i) (bTip 2 j)) ≠
      (target i (bTip 0 k), target i (bTip 2 k)) := by
  have h : ∀ i : Fin 4, ∃ k : Tip, ∀ j : Tip,
      (run solved (suffix i) (bTip 0 j), run solved (suffix i) (bTip 2 j)) ≠
      (target i (bTip 0 k), target i (bTip 2 k)) := by decide +kernel
  exact h i

/-- Even an arbitrarily long B-only tail after the unchanged suffix
    cannot realize this concrete loop-before-suffix endpoint. -/
theorem no_reorder (i : Fin 4) (w : List Shift) :
    run (run solved (suffix i)) (w.map bmove) ≠ target i := by
  obtain ⟨k,hk⟩ := missing_pair i
  intro he
  apply hk (cWord w k)
  exact (paired_read _ w k).symm.trans
    (congrArg (fun s : State => (s (bTip 0 k),s (bTip 2 k))) he)

/-- The obstruction is inside the certified 46,080-state family. -/
theorem target_in_family (i : Fin 4) :
    ∃ c : Shell.Index, Fto.Construct23.SelectedEightCore.state i c = target i := by
  obtain ⟨c,hc⟩ := Shell.represented Fto.HA.valid loop
  have hw : cWord (FullBPhysical.wordAt c 0) = cWord loop :=
    (FullBPhysical.wordAt_spec c 0).2.1.trans hc
  have he : eWord (FullBPhysical.wordAt c 0) = eWord loop :=
    (FullBPhysical.wordAt_spec c 0).2.2.trans loop_zero.symm
  have hr := CheckerSideSwap.same_run hw he solved
    (Fto.Construct23.BOrbitKey.bounded_legal (show legal solved from ⟨[],rfl⟩))
  refine ⟨c,?_⟩
  change run (run solved (((Fto.Construct23.SelectedEightCore.core c)).map bmove))
    (suffix i) = _
  rw [(Fto.Construct23.SelectedEightCore.core_spec c).2,hr]
  rfl

#print axioms target_in_family
#print axioms loop_zero
#print axioms no_reorder
end Fto.Construct23.ReorderObstruction
