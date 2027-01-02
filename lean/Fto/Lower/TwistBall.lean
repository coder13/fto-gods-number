import Fto.Lower.TwistCycle

/-! For the twist, both halves of a meet-in-the-middle search can use
one ball about the solved frames. The middle allows either no turn or
one turn. No seam constraint or permutation of individual centres is used. -/
namespace Fto.Lower.Twist
open Orbit

theorem split (a b : Nat) : within target (a+b) ↔
    ∃ x, within x a ∧ within (flip x) b := by
  constructor
  · rintro ⟨w,l,g⟩
    refine ⟨run solved (w.take a), ⟨undo (w.take a), ?_, 0, ?_⟩, w.drop a, ?_, ?_⟩
    · rw [undo_length,List.length_take]; omega
    · rw [run_undo]
      exact funext (by decide +kernel : ∀ i, solved i = frame 0 i)
    · rw [List.length_drop]; omega
    · rw [flip_run,show flip solved = target from
        funext (by decide +kernel : ∀ i, flip solved i = target i),
        ← run_append,List.take_append_drop]
      exact g
  · rintro ⟨x,⟨w,l,r,e⟩,h⟩
    apply flipped_frame r
    apply prepend (u := undo w) (n := b)
    · change within (run (flip (frame r)) (undo w)) b
      rw [← flip_run,← (run_eq x (frame r) w).mp e]
      exact h
    · rw [undo_length]; omega

def Gap (B : State → Prop) (x : State) :=
  B (flip x) ∨ ∃ m, B (step (flip x) m)

theorem meet (d : Nat) : within target (d+d+1) ↔
    ∃ x, within x d ∧ Gap (fun y => within y d) x := by
  rw [Nat.add_assoc,split]
  apply exists_congr
  intro x
  apply and_congr_right
  intro _
  constructor
  · rintro ⟨w,l,g⟩
    cases w with
    | nil => exact Or.inl ⟨[],by simp,g⟩
    | cons m v => exact Or.inr ⟨m,v,by simp at l; exact l,g⟩
  · rintro (h|⟨m,w,l,g⟩)
    · exact weaken h (by omega)
    · exact ⟨m::w,by simp; exact l,g⟩

theorem commuteFlip (k : Generator) (s : State) : act k (flip s) = flip (act k s) := by
    funext i
    let t := fun i : Site => if i.val < 24 then Fin.ofNat 60 (i.val ^^^ 2) else i
    change col k (s (t (pos k i))) = col k (s (pos k (t i)))
    have eq : ∀ k i, t (pos k i) = pos k (t i) := by unfold t; decide +kernel
    rw [eq]

theorem twice (s : State) : flip (flip s) = s := by
  let t := fun i : Site => if i.val < 24 then Fin.ofNat 60 (i.val ^^^ 2) else i
  have eq : ∀ i, t (t i) = i := by unfold t; decide +kernel
  exact funext fun i => congrArg s (eq i)

/-- Orient each crossing between two points of the same ball. The
two ends may coincide. At least one orientation must survive. -/
def OrientedGap (keep : State → Move → Prop) (B : State → Prop) (x : State) :=
  B (flip x) ∨ ∃ m, keep x m ∧ B (step (flip x) m)

theorem oriented (keep : State → Move → Prop)
    (both : ∀ x m, keep x m ∨ keep (step (flip x) m) (inverse m)) (d : Nat) :
    within target (d+d+1) ↔
    ∃ x, within x d ∧ OrientedGap keep (fun y => within y d) x := by
  rw [meet]
  constructor
  · rintro ⟨x,hx,h|⟨m,hm⟩⟩
    · exact ⟨x,hx,.inl h⟩
    rcases both x m with k|k
    · exact ⟨x,hx,.inr ⟨m,k,hm⟩⟩
    refine ⟨_,hm,.inr ⟨_,k,?_⟩⟩
    rw [central,twice,undo_step]
    exact hx
  · rintro ⟨x,hx,h|⟨m,_,hm⟩⟩
    · exact ⟨x,hx,.inl h⟩
    · exact ⟨x,hx,.inr ⟨m,hm⟩⟩

/-- A superset of the ball suffices on the lookup side. Only the
representatives of the left ball need to be enumerated. -/
theorem excludeOriented {R B : State → Prop} {keep : State → Move → Prop}
    (both : ∀ x m, keep x m ∨ keep (step (flip x) m) (inverse m))
    (stable : ∀ k x m, keep x m → keep (act k x) (mv k m))
    (cover : ∀ x, within x 11 → ∃ y, R y ∧ Related x y)
    (safe : ∀ y, within y 11 → B y) (miss : ∀ y, R y → ¬ OrientedGap keep B y) :
    ¬ upper 23 := by
  intro h
  obtain ⟨x,hx,hf⟩ := (oriented keep both 11).mp (h _ reachable)
  obtain ⟨y,hy,rel⟩ := cover x hx
  have fy : OrientedGap keep (fun t => within t 11) y := by
    clear hy
    unfold Related at rel
    induction rel with
    | start e => exact e.symm ▸ hf
    | change k _ ih =>
      rcases ih with e|⟨m,hm,hw⟩
      · exact .inl (by rw [← commuteFlip]; exact preserves k e)
      · refine .inr ⟨_,stable k _ _ hm,?_⟩
        rw [← commuteFlip,← show act k (step _ m) = step (act k _) (mv k m) from equiv k _ [m]]
        exact preserves k hw
  apply miss y hy
  rcases fy with e|⟨m,hm,hw⟩
  · exact .inl (safe _ e)
  · exact .inr ⟨m,hm,safe _ hw⟩

theorem exclude23 {R B : State → Prop} (cover : ∀ x, within x 11 → ∃ y, R y ∧ Related x y)
    (safe : ∀ y, within y 11 → B y) (miss : ∀ y, R y → ¬ Gap B y) :
    ¬ upper 23 := by
  apply excludeOriented (keep := fun _ _ => True) (by simp) (by simp) cover safe
  intro y hy h
  apply miss y hy
  simpa [OrientedGap,Gap] using h

#print axioms meet
#print axioms oriented
#print axioms excludeOriented
#print axioms exclude23
end Fto.Lower.Twist
