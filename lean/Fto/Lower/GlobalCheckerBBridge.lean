import Fto.Lower.GlobalCheckerCornerCriterion
import Fto.Lower.Batch

/-! Transport the checked A-face shell to the other checkerboard class.
The site permutation is an involution and conjugates each face turn. -/
namespace Fto.Lower.GlobalCheckerBBridge
open Fto.Algebra GlobalCheckerCornerCriterion

def p (i : Site) : Site :=
  Fin.ofNat 60 (readSite
    0x2c2b2a3534333837362928272625243b3a393231302f2e2d232221201b1a19181f1e1d1c16171415121310110e0f0c0d0a0b08090203000106070405 i)

def bMove (m : Shift) : Move :=
  match m.val with
  | 0 => 3 | 1 => 4 | 2 => 7 | 3 => 6
  | 4 => 11 | 5 => 12 | 6 => 15 | _ => 14

theorem invol : ∀ i, p (p i) = i := by decide +kernel

theorem conjugate : ∀ m i, src (bMove m) (p i) = p (src (move m) i) := by
  decide +kernel

theorem bridge (s : State) (w : List Shift) (i : Site) :
    run s (w.map bMove) (p i) = run (s ∘ p) (w.map move) i := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s (bMove m)) (w.map bMove) (p i) =
      run (step (s ∘ p) (move m)) (w.map move) i
    rw [ih]
    have h : step s (bMove m) ∘ p = step (s ∘ p) (move m) := by
      funext j
      exact congrArg s (conjugate m j)
    rw [h]

theorem tipBridge (s : State) (w : List Shift) (r : Fin 3) (i : Tip) :
    run s (w.map bMove) (p (tipSite r i)) =
      s (p (tipSite r (cWord w i))) := by
  rw [bridge,tips]
  rfl

theorem oneTurn (m : Shift) : ¬ exceptional (cWord [m]) := by
  have h : ∀ m : Shift,
      (∃ i : Tip, turn m i ≠ i) ∧ (∃ i : Tip, turn m i ≠ Fto.Algebra.flip i) := by
    decide +kernel
  intro e
  rcases e with e|e
  · obtain ⟨i,hi⟩ := (h m).1
    exact hi (congrFun e i)
  · obtain ⟨i,hi⟩ := (h m).2
    exact hi (congrFun e i)

theorem sameB {u v : List Shift} (hc : cWord u = cWord v)
    (he : eWord u = eWord v) (s : State) :
    run s (u.map bMove) = run s (v.map bMove) := by
  funext i
  have h := congrFun (sameRun hc he (s ∘ p)) (p i)
  rw [← bridge, ← bridge, invol] at h
  exact h

theorem backB (s : State) (w : List Shift) :
    run (run s (w.map bMove)) ((back w).map bMove) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    rw [back,List.map_append,run_append]
    change run (run (run (step s (bMove m)) (w.map bMove))
      ((back w).map bMove)) [bMove (Fto.Algebra.undo m)] = s
    rw [ih]
    change step (step s (bMove m)) (bMove (Fto.Algebra.undo m)) = s
    rw [(by decide +kernel : ∀ m, bMove (Fto.Algebra.undo m) = inverse (bMove m)) m]
    exact undo_step _ _

private theorem backLength (w : List Shift) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back,ih]

theorem shortenB (s : State) (w : List Shift) {n : Nat} (hs : within s n)
    (hw : ¬ exceptional (cWord w)) : within (run s (w.map bMove)) (n+10) := by
  have hi : cWord w ≠ id := fun h => hw (Or.inl h)
  have hf : cWord w ≠ Fto.Algebra.flip := fun h => hw (Or.inr h)
  obtain ⟨v,hv,hc,he⟩ := Fto.HA.short w hi hf
  rw [← sameB hc he s]
  apply prepend (u := (back v).map bMove) (n := n)
  · rw [backB]
    exact hs
  · rw [List.length_map,backLength]
    omega

theorem twoEntryB (s : State) (d w : List Shift) {n : Nat}
    (hs : within s n) (ht : within (run s (d.map bMove)) n)
    (hd : ¬ exceptional (cWord d)) :
    within (run s (w.map bMove)) (n+10) := by
  classical
  by_cases hw : exceptional (cWord w)
  · have hn : ¬ exceptional (cWord (back d ++ w)) := by
      intro h
      have hb : exceptional (cWord (back d)) := by
        apply peel hw
        rwa [← c_append]
      apply hd
      apply peel hb
      exact Or.inl (funext (c_back d))
    have h := shortenB (run s (d.map bMove)) (back d ++ w) ht hn
    rw [List.map_append,run_append,backB] at h
    exact h
  · exact shortenB s w hs hw

/-- A supplied entry scramble gives a bound from any free solved frame. -/
theorem fromFrame (r : Fin 12) (u : List Move) (hu : u.length ≤ 13) :
    within (run (Fto.Orbit.frame r) u) 13 := by
  refine ⟨Fto.Lower.undo u,?_,?_⟩
  · rw [Fto.Lower.undo_length]
    exact hu
  · rw [Fto.Lower.run_undo]
    exact ⟨r,rfl⟩

/-- Adapter for two independently replayed entry scrambles and a B-only
alignment. The target may be any B-only continuation of the first entry. -/
theorem coverAligned (r t : Fin 12) (u v : List Move) (d w : List Shift)
    (hu : u.length ≤ 13) (hv : v.length ≤ 13)
    (aligned : run (run (Fto.Orbit.frame r) u) (d.map bMove) =
      run (Fto.Orbit.frame t) v)
    (different : ¬ exceptional (cWord d)) :
    within (run (run (Fto.Orbit.frame r) u) (w.map bMove)) 23 := by
  have h := fromFrame r u hu
  have k := fromFrame t v hv
  rw [← aligned] at k
  exact twoEntryB _ d w h k different

theorem adjacent (s : State) (m : Shift) (w : List Shift) {n : Nat}
    (hs : within s n) (ht : within (step s (bMove m)) n) :
    within (run s (w.map bMove)) (n+10) :=
  twoEntryB s [m] w hs ht (oneTurn m)

end Fto.Lower.GlobalCheckerBBridge
