import Fto.Sliced
import Fto.Orbit

namespace Fto.Fmc31

theorem twice (s : State) (m : Move) :
    step (step s m) m = step s (inverse m) := by
  have h := undo_step (step (step s m) m) m
  rw [triple_step] at h
  exact h.symm

/-- A nominal 32 or 33 whose entrance ends in b and whose detour starts
with m. The shortened entrance reaches exactly the same terminal, so
the remaining witness can be kept verbatim. -/
theorem alternate (s : State) (p d tail : List Move) (b m : Move)
    (hp : p.length ≤ 8) (hd : d.length ≤ 4)
    (h : (m = inverse b ∧ p.length + 2 + d.length + tail.length ≤ 33) ∨
         (m = b ∧ p.length + 2 + d.length + tail.length ≤ 32)) :
    ∃ u : List Move, u.length ≤ 13 ∧ u.length + tail.length ≤ 31 ∧
      run s u = run s (p ++ [b,m] ++ d) := by
  rw [run_append, run_append]
  rcases h with ⟨hm,hs⟩ | ⟨hm,hs⟩ <;> subst m
  · refine ⟨p ++ d, by simp; omega, by simp; omega, ?_⟩
    rw [run_append]
    change _ = run (step (step (run s p) b) (inverse b)) d
    rw [undo_step]
  · refine ⟨p ++ [inverse b] ++ d, by simp; omega, by simp; omega, ?_⟩
    rw [run_append, run_append]
    change run (step (run s p) (inverse b)) d = run (step (step (run s p) b) b) d
    rw [twice]

open Sliced
def prev (x : Rows) (m : Move) : Rows :=
  fun j => x (src (inverse m) (Fin.ofNat 60 j)).val

theorem previous (x : Rows) (m : Move) (i : Nat) :
    lane (prev x m) i = step (lane x i) (inverse m) := by
  funext j
  have eq : Fin.ofNat 60 j.val = j := by
    apply Fin.ext
    exact Nat.mod_eq_of_lt j.isLt
  simp only [lane, prev, step, eq]

theorem checked (b : Batch) {n : Nat} (h : good b = true)
    (len : b.words.length ≤ n) (i : Fin b.count) :
    within (lane b.start i.val) n := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound b h.2 i) len

def arriving (z : State) (m : Move) : Prop :=
  within (step z (inverse m)) 23

theorem enter {s z : State} {m : Move} {p : List Move}
    (h : arriving z m) (hp : p.length ≤ 8)
    (he : step (run s p) m = z) : within s 31 := by
  unfold arriving at h
  rw [← he, undo_step] at h
  exact prepend h (by omega)

theorem direct {s : State} {p : List Move} (hp : p.length ≤ 9)
    (h : within (run s p) 22) : within s 31 :=
  prepend h (by omega)

-- Run on distinct site numbers to certify replacements independent of
-- the starting position. This also works for centres of different colours.
def labels : State := fun i => i.val
def ruleOK (pair : List Move × List Move) : Bool :=
  decide (pair.2.length < pair.1.length) &&
  decide (∀ i : Site, run labels pair.1 i = run labels pair.2 i)

private theorem source (w : List Move) (i : Site) :
    ∃ j : Site, ∀ s : State, run s w i = s j := by
  induction w with
  | nil => exact ⟨i,fun _ => rfl⟩
  | cons m w ih =>
    obtain ⟨j,h⟩ := ih
    exact ⟨src m j,fun s => h (step s m)⟩

theorem replaceSegment {u v : List Move} (h : ruleOK (u,v) = true)
    (s : State) (p t : List Move) :
    run s (p ++ u ++ t) = run s (p ++ v ++ t) ∧
    (p ++ v ++ t).length < (p ++ u ++ t).length := by
  simp only [ruleOK, Bool.and_eq_true, decide_eq_true_eq] at h
  have eq : run (run s p) u = run (run s p) v := by
    funext i
    obtain ⟨j,hj⟩ := source u i
    obtain ⟨k,hk⟩ := source v i
    have same := h.2 i
    rw [hj,hk] at same
    rw [hj,hk, show j = k from Fin.ext same]
  exact ⟨by simp only [run_append,eq], by simp [h.1]⟩

end Fto.Fmc31
#print axioms Fto.Fmc31.alternate
#print axioms Fto.Fmc31.enter
