import Fto.Model

namespace Fto.Replay
structure Certificate where
  start : Nat
  frame : Fin 12
  word : List Move

def good (c : Certificate) : Bool :=
  decide (c.word.length ≤ 26) && decide (∀ i : Site,
    run (readSite c.start) c.word i =
      solved (Fin.ofNat 60 (readSite (frameRow c.frame.val) i)))

theorem sound (c : Certificate) (h : good c = true) : within (readSite c.start) 26 := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨hl,hr⟩ := h
  exact ⟨c.word, hl, c.frame, funext hr⟩

theorem supports (cs : List Certificate) (h : cs.all good = true)
    (c : Certificate) (hc : c ∈ cs) : within (readSite c.start) 26 :=
  sound c (List.all_eq_true.mp h c hc)
end Fto.Replay
