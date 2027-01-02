import CyclicRingKey
import SignatureSort
/-! A B-invariant of the joint physical corner/centre readings at each tip.
    The same tip permutation acts on all three rows. -/
namespace Fto.Construct23.TipMultisetKey
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.BOrbitForest
open Fto.Construct23.WeakSliceCore Fto.Construct23.ArrivalUnion
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def triple (s : State) (i : Tip) : Nat :=
  65536 * s (bTip 0 i) + 256 * s (bTip 1 i) + s (bTip 2 i)

def key (s : State) : List Nat :=
  SignatureSort.sort ((List.finRange 12).map (triple s))

private theorem physical (m : Shift) (r : Fin 3) (i : Tip) :
    src (bmove m) (bTip r i) = bTip r (turn m i) := by
  have h : ∀ (m : Shift) (r : Fin 3) (i : Tip),
      src (bmove m) (bTip r i) = bTip r (turn m i) := by decide +kernel
  exact h m r i

private theorem turn_inj : ∀ (m : Shift) (i j : Tip),
    turn m i = turn m j → i = j := by decide +kernel

private theorem perm_tips (m : Shift) :
    ((List.finRange 12).map (turn m)).Perm (List.finRange 12) := by
  have hn : ((List.finRange 12).map (turn m)).Nodup :=
    List.pairwise_map.mpr ((List.nodup_finRange 12).imp
      (fun h e => h (turn_inj m _ _ e)))
  apply (List.perm_ext_iff_of_nodup hn (List.nodup_finRange 12)).mpr
  intro i
  constructor
  · intro _; exact List.mem_finRange _
  · intro _
    have hs : ∀ (m : Shift) (i : Tip), ∃ j : Tip, turn m j = i := by
      decide +kernel
    obtain ⟨j,hj⟩ := hs m i
    exact List.mem_map.mpr ⟨j,List.mem_finRange _,hj⟩

private theorem step_key (s : State) (m : Shift) :
    key (step s (bmove m)) = key s := by
  have ht (i : Tip) : triple (step s (bmove m)) i = triple s (turn m i) := by
    simp only [triple, step, physical]
  unfold key
  have hm : ((List.finRange 12).map (triple (step s (bmove m)))) =
      ((List.finRange 12).map (turn m)).map (triple s) := by
    rw [List.map_map]
    exact List.map_congr_left (fun i _ => ht i)
  rw [hm]
  exact SignatureSort.sort_congr ((perm_tips m).map (triple s))

theorem invariant {s t : State} (h : Reaches s t) : key s = key t := by
  obtain ⟨w,hw,rfl⟩ := h
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu]
  clear hu hw w
  induction u generalizing s with
  | nil => rfl
  | cons m u ih =>
    change key s = key (run (step s (bmove m)) (u.map bmove))
    exact (step_key s m).symm.trans ih

#print axioms invariant
end Fto.Construct23.TipMultisetKey
