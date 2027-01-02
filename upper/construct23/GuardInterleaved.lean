import GuardCoreOrbit

/-! Charged interleavings. Each replacement is an equality of physical
    actions at the state where that segment actually begins. -/
namespace Fto.Construct23.GuardInterleaved
open Fto Fto.Construct23.CheckerSideSwap Fto.Construct23.ElevenBlocks
open Fto.Construct23.ArrivalUnion

/-- Replacing two separated segments preserves the endpoint, with no
    commutativity assumption on the intervening moves. -/
theorem splice (s : State) (head h h' mid k k' : List Move)
    (eh : run (run s head) h' = run (run s head) h)
    (ek : run (run (run (run s head) h) mid) k' =
          run (run (run (run s head) h) mid) k) :
    run s (head ++ h' ++ mid ++ k') = run s (head ++ h ++ mid ++ k) := by
  simp only [run_append]
  rw [eh]
  exact ek

/-- Charge the replacement words and the unmodified head and middle.
    The endpoint must be the actual physical target. -/
theorem covered (r : Fin 12) (s : State) (head h h' mid k k' : List Move)
    (eh : run (run (frame r) head) h' = run (run (frame r) head) h)
    (ek : run (run (run (run (frame r) head) h) mid) k' =
          run (run (run (run (frame r) head) h) mid) k)
    (target : run (frame r) (head ++ h ++ mid ++ k) = s)
    (cost : head.length + h'.length + mid.length + k'.length ≤ n) :
    within s n := by
  have eq := (splice (frame r) head h h' mid k k' eh ek).trans target
  refine ⟨back (head ++ h' ++ mid ++ k'), ?_, ?_⟩
  · simp only [back_length, List.length_append]
    omega
  · rw [← eq, undo]
    exact frame_goal r

/-- Price both B segments independently. The middle may leave the block.
    The two coordinate equalities are used at different physical states. -/
theorem priced_interleaved (r : Fin 12) (head mid : List Move)
    (h k : List Fto.Algebra.Shift) (c c' : Fto.Shell.Index)
    (e e' : Fto.Algebra.Edge) (d d' n : Nat) (hd : d < 12) (hd' : d' < 12)
    (hit : (Fto.Shell.reach c).testBit (Fto.Shell.addr d e) = true)
    (hit' : (Fto.Shell.reach c').testBit (Fto.Shell.addr d' e') = true)
    (hc : Fto.Algebra.cWord h = Fto.Shell.perm c) (he : Fto.Algebra.eWord h = e)
    (hk : Fto.Algebra.cWord k = Fto.Shell.perm c') (hek : Fto.Algebra.eWord k = e')
    (cost : head.length + d + mid.length + d' ≤ n) :
    within (run (frame r) (head ++ h.map bmove ++ mid ++ k.map bmove)) n := by
  obtain ⟨v, hv, hvc, hve⟩ := priced d hd c e hit
  obtain ⟨w, hw, hwc, hwe⟩ := priced d' hd' c' e' hit'
  have eh := same_run (hvc.trans hc.symm) (hve.trans he.symm)
    (run (frame r) head) (bounded_run _ (frame_bounded r) head)
  have ek := same_run (hwc.trans hk.symm) (hwe.trans hek.symm)
    (run (run (run (frame r) head) (h.map bmove)) mid)
    (bounded_run _ (bounded_run _ (bounded_run _ (frame_bounded r) head) _) mid)
  apply covered r _ head (h.map bmove) (v.map bmove) mid (k.map bmove)
    (w.map bmove) eh ek rfl
  simp only [List.length_map]
  omega

/-- Price both A segments independently. The middle may leave the block.
    The two coordinate equalities are used at different physical states. -/
theorem priced_interleaved_A (r : Fin 12) (head mid : List Move)
    (h k : List Fto.Algebra.Shift) (c c' : Fto.Shell.Index)
    (e e' : Fto.Algebra.Edge) (d d' n : Nat) (hd : d < 12) (hd' : d' < 12)
    (hit : (Fto.Shell.reach c).testBit (Fto.Shell.addr d e) = true)
    (hit' : (Fto.Shell.reach c').testBit (Fto.Shell.addr d' e') = true)
    (hc : Fto.Algebra.cWord h = Fto.Shell.perm c) (he : Fto.Algebra.eWord h = e)
    (hk : Fto.Algebra.cWord k = Fto.Shell.perm c') (hek : Fto.Algebra.eWord k = e')
    (cost : head.length + d + mid.length + d' ≤ n) :
    within (run (frame r) (head ++ h.map Fto.Algebra.move ++ mid ++ k.map Fto.Algebra.move)) n := by
  obtain ⟨v, hv, hvc, hve⟩ := priced d hd c e hit
  obtain ⟨w, hw, hwc, hwe⟩ := priced d' hd' c' e' hit'
  have eh := Fto.Algebra.sameRun (hvc.trans hc.symm) (hve.trans he.symm)
    (run (frame r) head)
  have ek := Fto.Algebra.sameRun (hwc.trans hk.symm) (hwe.trans hek.symm)
    (run (run (run (frame r) head) (h.map Fto.Algebra.move)) mid)

  apply covered r _ head (h.map Fto.Algebra.move) (v.map Fto.Algebra.move) mid (k.map Fto.Algebra.move)
    (w.map Fto.Algebra.move) eh ek rfl
  simp only [List.length_map]
  omega

/-- Price an A segment followed by a B segment independently. The middle may leave the block.
    The two coordinate equalities are used at different physical states. -/
theorem priced_A_middle_B (r : Fin 12) (head mid : List Move)
    (h k : List Fto.Algebra.Shift) (c c' : Fto.Shell.Index)
    (e e' : Fto.Algebra.Edge) (d d' n : Nat) (hd : d < 12) (hd' : d' < 12)
    (hit : (Fto.Shell.reach c).testBit (Fto.Shell.addr d e) = true)
    (hit' : (Fto.Shell.reach c').testBit (Fto.Shell.addr d' e') = true)
    (hc : Fto.Algebra.cWord h = Fto.Shell.perm c) (he : Fto.Algebra.eWord h = e)
    (hk : Fto.Algebra.cWord k = Fto.Shell.perm c') (hek : Fto.Algebra.eWord k = e')
    (cost : head.length + d + mid.length + d' ≤ n) :
    within (run (frame r) (head ++ h.map Fto.Algebra.move ++ mid ++ k.map bmove)) n := by
  obtain ⟨v, hv, hvc, hve⟩ := priced d hd c e hit
  obtain ⟨w, hw, hwc, hwe⟩ := priced d' hd' c' e' hit'
  have eh := Fto.Algebra.sameRun (hvc.trans hc.symm) (hve.trans he.symm)
    (run (frame r) head)
  have ek := same_run (hwc.trans hk.symm) (hwe.trans hek.symm)
    (run (run (run (frame r) head) (h.map Fto.Algebra.move)) mid)
    (bounded_run _ (bounded_run _ (bounded_run _ (frame_bounded r) head) _) mid)
  apply covered r _ head (h.map Fto.Algebra.move) (v.map Fto.Algebra.move) mid (k.map bmove)
    (w.map bmove) eh ek rfl
  simp only [List.length_map]
  omega

/-- Price a B segment followed by an A segment independently. The middle may leave the block.
    The two coordinate equalities are used at different physical states. -/
theorem priced_B_middle_A (r : Fin 12) (head mid : List Move)
    (h k : List Fto.Algebra.Shift) (c c' : Fto.Shell.Index)
    (e e' : Fto.Algebra.Edge) (d d' n : Nat) (hd : d < 12) (hd' : d' < 12)
    (hit : (Fto.Shell.reach c).testBit (Fto.Shell.addr d e) = true)
    (hit' : (Fto.Shell.reach c').testBit (Fto.Shell.addr d' e') = true)
    (hc : Fto.Algebra.cWord h = Fto.Shell.perm c) (he : Fto.Algebra.eWord h = e)
    (hk : Fto.Algebra.cWord k = Fto.Shell.perm c') (hek : Fto.Algebra.eWord k = e')
    (cost : head.length + d + mid.length + d' ≤ n) :
    within (run (frame r) (head ++ h.map bmove ++ mid ++ k.map Fto.Algebra.move)) n := by
  obtain ⟨v, hv, hvc, hve⟩ := priced d hd c e hit
  obtain ⟨w, hw, hwc, hwe⟩ := priced d' hd' c' e' hit'
  have eh := same_run (hvc.trans hc.symm) (hve.trans he.symm)
    (run (frame r) head) (bounded_run _ (frame_bounded r) head)
  have ek := Fto.Algebra.sameRun (hwc.trans hk.symm) (hwe.trans hek.symm)
    (run (run (run (frame r) head) (h.map bmove)) mid)
  apply covered r _ head (h.map bmove) (v.map bmove) mid (k.map Fto.Algebra.move)
    (w.map Fto.Algebra.move) eh ek rfl
  simp only [List.length_map]
  omega

#print axioms splice
#print axioms covered
#print axioms priced_interleaved
#print axioms priced_interleaved_A
#print axioms priced_A_middle_B
#print axioms priced_B_middle_A
end Fto.Construct23.GuardInterleaved
