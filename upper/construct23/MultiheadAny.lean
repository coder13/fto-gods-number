import MultiheadBlocks

/-! Sparse exception repairs may use different solved frames. -/
namespace Fto.Construct23.MultiheadAny
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def repairs (a : State) : Prop :=
  ∀ p ∈ Shell.tails, ∃ x : List Shift, ∃ r : Fin 12, ∃ k : List Move,
    cWord x = Shell.perm p.1 ∧ eWord x = p.2 ∧ k.length ≤ 23 ∧
    run a (x.map bmove) = run (frame r) k

theorem covered (r : Fin 12) (h : List Move) (hc : h.length ≤ 13)
    (hr : repairs (run (frame r) h))
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (frame r) h) w) 23 := by
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu]
  have hb := bounded_run _ (frame_bounded r) h
  rcases Shell.sparse HA.valid u with ht | ⟨v,hv,hcv,hev⟩
  · obtain ⟨p,hp,hcu,heu⟩ := ht
    obtain ⟨x,t,k,hcx,hex,hk,he⟩ := hr p hp
    have eq := same_run (hcx.trans hcu.symm) (hex.trans heu.symm)
      (run (frame r) h) hb
    exact forward (frame_goal t) k hk (he.symm.trans eq)
  · apply forward (frame_goal r) (h ++ v.map bmove)
    · rw [List.length_append, List.length_map]; omega
    · rw [run_append, same_run hcv hev _ hb]

theorem from_table (a : State)
    (xs : List (List Shift × Fin 12 × List Move)) (hl : xs.length = 32)
    (ok : ∀ i : Fin 32,
      let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
      let z := xs[i.val]'(by rw [hl]; exact i.isLt)
      cWord z.1 = Shell.perm p.1 ∧ eWord z.1 = p.2 ∧
      z.2.2.length ≤ 23 ∧ run a (z.1.map bmove) = run (frame z.2.1) z.2.2) :
    repairs a := by
  intro p hp
  obtain ⟨i,hi,he⟩ := List.getElem_of_mem hp
  have hi' : i < 32 := by simpa only [Shell.tail_size] using hi
  have h := ok ⟨i,hi'⟩
  dsimp only at h
  rw [he] at h
  exact ⟨_, _, _, h.1, h.2.1, h.2.2.1, h.2.2.2⟩

#print axioms covered
end Fto.Construct23.MultiheadAny
