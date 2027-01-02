import ElevenBlocks
import Fto.Thin

/-! A sparse-shell certificate for a long arrival.  All repairs compare
    complete states in the same physical frame. -/
namespace Fto.Construct23.MultiheadBlocks
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ArrivalUnion Fto.Construct23.ElevenBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def repairs (a b : State) (cost : Nat) : Prop :=
  ∀ p ∈ Shell.tails, ∃ x y : List Shift,
    cWord x = Shell.perm p.1 ∧ eWord x = p.2 ∧
    y.length + cost ≤ 23 ∧ run a (x.map bmove) = run b (y.map bmove)

theorem forward {g s : State} (hg : goal g) (w : List Move)
    (hw : w.length ≤ 23) (he : run g w = s) : within s 23 := by
  refine ⟨back w, ?_, ?_⟩
  · rw [back_length]; exact hw
  · rw [← he, ArrivalUnion.undo]; exact hg

/-- A head of cost at most 13, together with charged repairs for exactly
    the 32 exceptional B actions, covers its full B orbit. -/
theorem covered (r : Fin 12) (h : List Move) (t : Fin 12) (k : List Move)
    (hc : h.length ≤ 13)
    (hr : repairs (run (frame r) h) (run (frame t) k) k.length)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (frame r) h) w) 23 := by
  obtain ⟨u, hu⟩ := lift_word w hw
  rw [← hu]
  have hb := bounded_run _ (frame_bounded r) h
  rcases Shell.sparse HA.valid u with ht | ⟨v,hv,hcv,hev⟩
  · obtain ⟨p,hp,hcu,heu⟩ := ht
    obtain ⟨x,y,hcx,hey,hy,he⟩ := hr p hp
    have eq := same_run (hcx.trans hcu.symm) (hey.trans heu.symm)
      (run (frame r) h) hb
    apply forward (frame_goal t) (k ++ y.map bmove)
    · rw [List.length_append, List.length_map]; omega
    · rw [run_append, ← he, eq]
  · apply forward (frame_goal r) (h ++ v.map bmove)
    · rw [List.length_append, List.length_map]; omega
    · rw [run_append, same_run hcv hev _ hb]

/-- Check a table of 32 repairs in the order of the certified exceptional
    actions.  The table may contain different destination words at each row. -/
theorem repairs_of_table (a b : State) (cost : Nat)
    (xs : List (List Shift × List Shift)) (hl : xs.length = 32)
    (ok : ∀ i : Fin 32,
      let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
      let xy := xs[i.val]'(by rw [hl]; exact i.isLt)
      cWord xy.1 = Shell.perm p.1 ∧ eWord xy.1 = p.2 ∧
      xy.2.length + cost ≤ 23 ∧ run a (xy.1.map bmove) = run b (xy.2.map bmove)) :
    repairs a b cost := by
  intro p hp
  obtain ⟨i, hi, he⟩ := List.getElem_of_mem hp
  have hi' : i < 32 := by simpa only [Shell.tail_size] using hi
  have h := ok ⟨i, hi'⟩
  dsimp only at h
  rw [he] at h
  exact ⟨_, _, h.1, h.2.1, h.2.2.1, h.2.2.2⟩

/-- Exception destinations can have different charged heads. -/
def repairsFrom (a : State) (t : Fin 12) : Prop :=
  ∀ p ∈ Shell.tails, ∃ x : List Shift, ∃ k : List Move,
    cWord x = Shell.perm p.1 ∧ eWord x = p.2 ∧ k.length ≤ 23 ∧
    run a (x.map bmove) = run (frame t) k

theorem coveredFrom (r : Fin 12) (h : List Move)
    (hc : h.length ≤ 13)
    (hr : repairsFrom (run (frame r) h) r)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (frame r) h) w) 23 := by
  obtain ⟨u, hu⟩ := lift_word w hw
  rw [← hu]
  have hb := bounded_run _ (frame_bounded r) h
  rcases Shell.sparse HA.valid u with ht | ⟨v,hv,hcv,hev⟩
  · obtain ⟨p,hp,hcu,heu⟩ := ht
    obtain ⟨x,k,hcx,hex,hk,he⟩ := hr p hp
    have eq := same_run (hcx.trans hcu.symm) (hex.trans heu.symm)
      (run (frame r) h) hb
    exact forward (frame_goal r) k hk (he.symm.trans eq)
  · apply forward (frame_goal r) (h ++ v.map bmove)
    · rw [List.length_append, List.length_map]; omega
    · rw [run_append, same_run hcv hev _ hb]

theorem from_table (a : State) (t : Fin 12)
    (xs : List (List Shift × List Move)) (hl : xs.length = 32)
    (ok : ∀ i : Fin 32,
      let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
      let xk := xs[i.val]'(by rw [hl]; exact i.isLt)
      cWord xk.1 = Shell.perm p.1 ∧ eWord xk.1 = p.2 ∧
      xk.2.length ≤ 23 ∧ run a (xk.1.map bmove) = run (frame t) xk.2) :
    repairsFrom a t := by
  intro p hp
  obtain ⟨i, hi, he⟩ := List.getElem_of_mem hp
  have hi' : i < 32 := by simpa only [Shell.tail_size] using hi
  have h := ok ⟨i, hi'⟩
  dsimp only at h
  rw [he] at h
  exact ⟨_, _, h.1, h.2.1, h.2.2.1, h.2.2.2⟩

/-- The general radius-priced version.  The producer must repair every
    corner/edge coordinate whose certified radius bit is absent. -/
theorem coveredAt (r : Fin 12) (h : List Move) (d : Nat) (hd : d < 12)
    (cost : h.length + d ≤ 23)
    (holes : ∀ (c : Shell.Index) (e : Edge),
      (Shell.reach c).testBit (Shell.addr d e) = false →
      ∃ x : List Shift, ∃ k : List Move,
        cWord x = Shell.perm c ∧ eWord x = e ∧ k.length ≤ 23 ∧
        run (run (frame r) h) (x.map bmove) = run (frame r) k)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (frame r) h) w) 23 := by
  obtain ⟨u, hu⟩ := lift_word w hw
  rw [← hu]
  have hb := bounded_run _ (frame_bounded r) h
  obtain ⟨c, hc⟩ := Shell.represented HA.valid u
  cases ht : (Shell.reach c).testBit (Shell.addr d (eWord u)) with
  | true =>
    obtain ⟨v,hv,hcv,hev⟩ := Shell.witness HA.valid d hd c (eWord u) ht
    apply forward (frame_goal r) (h ++ v.map bmove)
    · rw [List.length_append, List.length_map]; omega
    · rw [run_append, same_run (hcv.trans hc) hev _ hb]
  | false =>
    obtain ⟨x,k,hcx,hex,hk,he⟩ := holes c (eWord u) ht
    exact forward (frame_goal r) k hk
      (he.symm.trans (same_run (hcx.trans hc) hex _ hb))

#print axioms covered
end Fto.Construct23.MultiheadBlocks
