import Fto.Lower.Batch

/-! Scan one direction of each scramble pair. Both labelled endpoints are
required. No inverse function on a mixed centre colouring is assumed. -/
namespace Fto.Lower.GlobalInverse
open Orbit

private def tagged : State := fun i => i.val

private theorem relabel (f : Nat → Nat) (x : State) (w : List Move) :
    run (f ∘ x) w = f ∘ run x w := by
  induction w generalizing x with
  | nil => rfl
  | cons m w ih => exact ih (step x m)

private theorem same {a b : List Move} (h : run tagged a = run tagged b) (x : State) :
    run x a = run x b := by
  let f := fun v => x (Fin.ofNat 60 v)
  have e : f ∘ tagged = x := by
    funext i
    exact congrArg x (Fin.ext (Nat.mod_eq_of_lt i.isLt))
  calc
    run x a = f ∘ run tagged a := by rw [← relabel,e]
    _ = f ∘ run tagged b := by rw [h]
    _ = run x b := by rw [← relabel,e]

/-- Normalize on distinct site labels so the reverse action survives. -/
theorem both (w : List Move) : ∃ v : List Move, v.length ≤ w.length ∧ normal v ∧
    (∀ x, run x v = run x w) ∧ (∀ x, run x (undo v) = run x (undo w)) := by
  obtain ⟨v,l,h,n⟩ := normalize tagged w
  refine ⟨v,l,n,same h,?_⟩
  intro x
  apply (run_eq _ _ _).mp
  rw [← same h]
  simpa only [undo_undo] using run_undo x (undo v)

/-- A scanner keeps a scramble when its forward endpoint has no greater rank.
It must emit both endpoints for every retained word, even repeated hits. -/
def scanned (rank : State → Nat) (n : Nat) (x : State) : Prop :=
  ∃ w : List Move, ∃ r : Fin 12, w.length ≤ n ∧ normal w ∧
    rank (run solved w) ≤ rank (run solved (undo w)) ∧
    (x = run (frame r) w ∨ x = run (frame r) (undo w))

theorem exact_scan (rank : State → Nat) (n : Nat) (x : State) :
    within x n ↔ scanned rank n x := by
  constructor
  · rintro ⟨u,l,r,h⟩
    have start : x = run (frame r) (undo u) := (run_eq _ _ _).mp h
    rcases Nat.le_total (rank (run solved u)) (rank (run solved (undo u))) with le|le
    · obtain ⟨v,lv,nv,f,b⟩ := both u
      exact ⟨v,r,Nat.le_trans lv l,nv,by rw [f,b]; exact le,.inr (start.trans (b _).symm)⟩
    · obtain ⟨v,lv,nv,f,b⟩ := both (undo u)
      rw [undo_length] at lv
      exact ⟨v,r,Nat.le_trans lv l,nv,by rw [f,b,undo_undo]; exact le,.inl (start.trans (f _).symm)⟩
  · rintro ⟨w,r,l,_,_,e|e⟩
    · exact ⟨undo w,by rwa [undo_length],r,by rw [e,run_undo]; rfl⟩
    · exact ⟨w,l,r,(run_eq _ _ _).mpr e⟩

#print axioms exact_scan
end Fto.Lower.GlobalInverse
