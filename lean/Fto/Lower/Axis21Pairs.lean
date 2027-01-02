import Fto.Lower.Axis21
import Fto.Lower.Stabilizer

namespace Fto.Lower.Axis21
open Orbit
set_option maxRecDepth 8192
set_option maxHeartbeats 180000000

private def maps : List (List Generator) :=
[[], [3], [5], [1, 2], [1, 4], [3, 5], [4, 2], [1, 2, 3], [1, 2, 5], [1, 3, 2], [1, 3, 4], [1, 4, 5], [1, 5, 2], [1, 5, 4], [2, 2, 1], [3, 4, 2], [4, 2, 3], [4, 2, 5], [4, 5, 2], [1, 2, 1, 4], [1, 2, 3, 5], [1, 3, 2, 3], [1, 5, 2, 3], [2, 2, 1, 3], [2, 2, 1, 5], [2, 2, 3, 2], [2, 2, 5, 2], [2, 2, 5, 4], [2, 3, 2, 1], [2, 3, 2, 2], [2, 3, 2, 4], [2, 5, 2, 1], [3, 2, 2, 1], [4, 5, 2, 3], [5, 2, 2, 1], [0, 2, 4, 5, 0], [0, 3, 2, 4, 0], [1, 2, 1, 3, 4], [1, 2, 1, 5, 4], [1, 2, 3, 4, 2], [1, 2, 4, 5, 2], [1, 5, 2, 1, 4], [2, 2, 5, 2, 3], [2, 5, 2, 1, 3], [4, 2, 1, 3, 2], [0, 3, 2, 4, 0, 5], [1, 2, 2, 3, 2, 4], [1, 2, 4, 5, 2, 3]]
def keep (a b : Move) : Prop := a = 0 ∧ b ∈ ([1,3,7,9,11,15] : List Move)

private theorem reps : ∀ a b, allow a b = true →
    ∃ gs, transform gs candidate = candidate ∧ keep (turn gs a) (turn gs b) := by
  have fixed : ∀ gs ∈ maps, ∀ i, transform gs candidate i = candidate i := by
    decide +kernel
  have cover : ∀ a b, allow a b = true →
      ∃ gs ∈ maps, keep (turn gs a) (turn gs b) := by
    unfold keep
    decide +kernel
  intro a b h
  obtain ⟨gs,hg,he⟩ := cover a b h
  exact ⟨gs,funext (fixed gs hg),he⟩

private theorem moveAction (gs : List Generator) (s : State) (m : Move) :
    transform gs (step s m) = step (transform gs s) (turn gs m) := by
  induction gs generalizing s m with
  | nil => rfl
  | cons g gs ih =>
    change transform gs (act g (step s m)) = _
    have e : act g (step s m) = step (act g s) (mv g m) := equiv g s [m]
    rw [e]
    exact ih _ _

/-- The exact remaining mathematical obligation is to exclude six families
of length at most 21 after the two specified turns. -/
theorem exclude (tails : ∀ a b, keep a b →
    ¬ within (step (step candidate a) b) 21) :
    ¬ within candidate 23 ∧ ¬ upper 23 := by
  have zero : ∀ r, ∃ i, candidate i ≠ frame r i := by decide +kernel
  have one : ∀ m r, ∃ i, step candidate m i ≠ frame r i := by decide +kernel
  have no : ¬ within candidate 23 := by
    rintro ⟨w,l,g⟩
    obtain ⟨v,lv,e,norm⟩ := normalize candidate w
    rw [← e] at g
    match v with
    | [] =>
      obtain ⟨r,h⟩ := g
      obtain ⟨i,bad⟩ := zero r
      exact bad (congrFun h i)
    | [m] =>
      obtain ⟨r,h⟩ := g
      obtain ⟨i,bad⟩ := one m r
      exact bad (congrFun h i)
    | m :: n :: v =>
      obtain ⟨gs,fix,chosen⟩ := reps m n (norm [] m n v rfl)
      have rest : within (step (step candidate m) n) 21 :=
        ⟨v,by simp only [List.length_cons] at lv; omega,g⟩
      have tr : within (transform gs (step (step candidate m) n)) 21 :=
        Orbit.expand (fun _ he => he.symm ▸ rest) _ (transform_related gs _)
      rw [moveAction,moveAction,fix] at tr
      exact tails _ _ chosen tr
  exact ⟨no,fun h => no (h candidate reachable)⟩

#print axioms exclude
end Fto.Lower.Axis21
