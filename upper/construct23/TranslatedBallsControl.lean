import TranslatedBalls

namespace Fto.Construct23.TranslatedBallsControl
open Fto Fto.Construct23.ArrivalUnion Fto.Construct23.TranslatedBalls

def cyc (s : State) (a : Fin 3) : State :=
  if a = 0 then s else if a = 1 then step s 3 else step (step s 3) 3

def cw (a : Fin 3) : List Move :=
  if a = 0 then [] else if a = 1 then [3] else [3,3]

private theorem cases3 (a : Fin 3) : a = 0 ∨ a = 1 ∨ a = 2 := by
  exact (show ∀ a : Fin 3, a = 0 ∨ a = 1 ∨ a = 2 by decide) a

private theorem vals : (2 : Fin 3) ≠ 0 ∧ (2 : Fin 3) ≠ 1 := by decide

def cycleAction : Action (Fin 3) where
  act := cyc
  mul := (· + ·)
  inv := Neg.neg
  compose := by
    intro s a b
    rcases cases3 a with h|h|h <;> subst a <;>
      rcases cases3 b with h|h|h <;> subst b
    all_goals
      simp only [show (0 : Fin 3) + 0 = 0 by decide,
        show (0 : Fin 3) + 1 = 1 by decide,
        show (0 : Fin 3) + 2 = 2 by decide,
        show (1 : Fin 3) + 0 = 1 by decide,
        show (1 : Fin 3) + 1 = 2 by decide,
        show (1 : Fin 3) + 2 = 0 by decide,
        show (2 : Fin 3) + 0 = 2 by decide,
        show (2 : Fin 3) + 1 = 0 by decide,
        show (2 : Fin 3) + 2 = 1 by decide]
      simp [cyc, vals.1, vals.2, triple_step]
  cancel := by
    intro a b
    exact (show ∀ a b : Fin 3, a + (-a + b) = b by decide) a b
  word := cw
  realizes := by
    intro s a
    rcases cases3 a with h|h|h <;> subst a <;>
      simp [cw, cyc, run, vals.1, vals.2]

theorem control : ∀ g : Fin 3, within (cyc solved g) 23 := by
  refine cycleAction.sparse solved solved [] (fun _ : Unit => solved)
    (fun _ => [3]) (fun _ => 1) solved_goal rfl
    (fun _ => solved_goal) (fun _ => ?_) 1 (by decide) [2] ?_ ?_
  · rfl
  · intro g hg
    rcases cases3 g with h|h|h <;> subst g
    · decide
    · decide
    · exact False.elim (hg (by simp))
  · intro g hg
    have e : g = 2 := by simpa using hg
    subst g
    exact ⟨(), by decide⟩

#print axioms control
end Fto.Construct23.TranslatedBallsControl
