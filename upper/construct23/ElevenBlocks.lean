import CheckerSideSwap
import ArrivalUnion

/-! Eleven concrete arrivals. The B-tail diameter theorem applies to the
    entire labelled action, so the full B orbit needs no per-state replay. -/
namespace Fto.Construct23.ElevenBlocks
open Fto Fto.Construct23.CheckerSideSwap Fto.Construct23.ArrivalUnion
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def frame (r : Fin 12) : State :=
  fun p => solved (Fin.ofNat 60 (readSite (frameRow r.val) p))

theorem frame_goal (r : Fin 12) : goal (frame r) := ⟨r, rfl⟩
theorem frame_bounded : ∀ r, bounded (frame r) := by
  unfold bounded frame
  decide +kernel

theorem bounded_run (s : State) (hs : bounded s) (w : List Move) :
    bounded (run s w) := by
  induction w generalizing s with
  | nil => exact hs
  | cons m w ih => exact ih (step s m) (fun p => hs (src m p))

/-- A bounded head followed by an arbitrary B word is priced by the
    certified B diameter. All equalities hold on complete physical states. -/
theorem tail_covered (g : State) (hg : goal g) (hb : bounded g)
    (head tail : List Move) (ht : ∀ m ∈ tail, onB m)
    (cost : head.length + 11 ≤ 23) :
    within (run (run g head) tail) 23 := by
  obtain ⟨v, _, hv, he⟩ := eleven_native tail ht
  have eq : run g (head ++ v) = run (run g head) tail := by
    rw [run_append, he (run g head) (bounded_run g hb head)]
  refine ⟨back (head ++ v), ?_, ?_⟩
  · rw [back_length, List.length_append]
    omega
  · rw [← eq, undo]
    exact hg

/-- A full-state B transporter, in the same physical frame. -/
def reaches (a b : State) : Prop :=
  ∃ w, (∀ m ∈ w, onB m) ∧ run a w = b

theorem reaches_trans {a b c : State} (hab : reaches a b) (hbc : reaches b c) :
    reaches a c := by
  obtain ⟨u,hu,eu⟩ := hab
  obtain ⟨v,hv,ev⟩ := hbc
  refine ⟨u ++ v, ?_, ?_⟩
  · intro m hm
    rcases List.mem_append.mp hm with h | h
    · exact hu m h
    · exact hv m h
  · rw [run_append, eu, ev]

/-- The bridge and the destination tail are compressed together. Their
    uncompressed lengths need no separate budget. -/
theorem anchor_covered (r : Fin 12) (head : List Move) (anchor s : State)
    (cost : head.length + 11 ≤ 23)
    (bridge : reaches (run (frame r) head) anchor)
    (tail : reaches anchor s) : within s 23 := by
  obtain ⟨w,hw,he⟩ := reaches_trans bridge tail
  rw [← he]
  exact tail_covered _ (frame_goal r) (frame_bounded r) head w hw cost

-- Frame and head from the eleven selected native blocks.
def headData : Nat → Fin 12 × List Move
  | 0 => (5, [4,0,14,8,14,13,15,2,1,3,13])
  | 1 => (5, [12,14,10,14,2,12,13,15,2,1,3,13])
  | 2 => (11, [12,10,4,6,7,2,15,9,2,9,11,13])
  | 3 => (0, [3,9,12,8,13,2,3,9,3,6,7,13])
  | 4 => (0, [3,9,12,8,13,2,3,6,9,3,7,13])
  | 5 => (0, [3,12,9,10,14,2,12,13,2,6,7,13])
  | 6 => (8, [7,9,10,15,10,3,12,15,10,13,3,1])
  | 7 => (8, [7,9,10,15,10,12,15,10,3,13,3,1])
  | 8 => (8, [7,9,10,3,15,10,12,15,10,13,3,1])
  | 9 => (4, [7,9,7,5,12,6,10,6,13,8,7,2])
  | 10 => (4, [7,9,12,7,5,6,10,6,13,8,7,2])
  | _ => (0, [])

theorem head_cost : ∀ i : Fin 11, (headData i.val).2.length + 11 ≤ 23 := by
  decide +kernel

def member (i : Fin 11) (s : State) : Prop :=
  ∃ w, (∀ m ∈ w, onB m) ∧ run (run (frame (headData i.val).1) (headData i.val).2) w = s

theorem covered (i : Fin 11) {s : State} (h : member i s) : within s 23 := by
  obtain ⟨w, hw, he⟩ := h
  rw [← he]
  exact tail_covered _ (frame_goal _) (frame_bounded _) _ _ hw (head_cost i)

theorem union_covered {s : State} (h : ∃ i, member i s) : within s 23 := by
  obtain ⟨i, hi⟩ := h
  exact covered i hi

#print axioms tail_covered
#print axioms union_covered
end Fto.Construct23.ElevenBlocks
