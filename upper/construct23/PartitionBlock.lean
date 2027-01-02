import PartitionTransport
import MultiheadAny

/-! A priced alternate entrance certified by a symbolic partition identity. -/
namespace Fto.Construct23.PartitionBlock
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 1000000000

theorem covered (r : Fin 12) (head u v : List Move) (d : List Shift)
    (ordinary : head.length + u.length + 10 ≤ 23)
    (alternate : head.length + v.length + 9 ≤ 23)
    (bridge : run (run (run (frame r) head) u) (d.map bmove) =
      run (run (frame r) head) v)
    (repair : ∀ p ∈ Shell.tails, ∃ z : List Shift, z.length ≤ 9 ∧
      cWord (d ++ z) = Shell.perm p.1 ∧ eWord (d ++ z) = p.2)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (run (frame r) head) u) w) 23 := by
  obtain ⟨q,hq⟩ := lift_word w hw
  rw [← hq]
  let x := run (frame r) head
  let y := run x u
  have hy : bounded y := bounded_run _ (bounded_run _ (frame_bounded r) head) u
  change within (run y (q.map bmove)) 23
  rcases Shell.sparse HA.valid q with ht | ⟨t,ht,hct,het⟩
  · obtain ⟨p,hp,hcq,heq⟩ := ht
    obtain ⟨z,hz,hcz,hez⟩ := repair p hp
    have eq := same_run (hcz.trans hcq.symm) (hez.trans heq.symm) y hy
    apply forward (frame_goal r) (head ++ v ++ z.map bmove)
    · simp only [List.length_append, List.length_map]
      omega
    · rw [run_append, run_append]
      change run (run x v) (z.map bmove) = _
      rw [← bridge, ← run_append, ← List.map_append, eq]
  · apply forward (frame_goal r) (head ++ u ++ t.map bmove)
    · simp only [List.length_append, List.length_map]
      omega
    · rw [run_append, run_append, same_run hct het y hy]

#print axioms covered
end Fto.Construct23.PartitionBlock
