import Fto.Model

namespace Fto.Construct23

/-- A move can pass another move on every labelled state. -/
def Commutes (a b : Move) : Prop :=
  ∀ s : State, step (step s a) b = step (step s b) a

/-- A finite test for commutation on individually labelled sites. -/
def SiteCommutes (a b : Move) : Prop :=
  ∀ i : Site, src a (src b i) = src b (src a i)

set_option maxHeartbeats 4000000 in
instance (a b : Move) : Decidable (SiteCommutes a b) := by
  unfold SiteCommutes
  infer_instance

theorem commutesOfSites {a b : Move} (h : SiteCommutes a b) : Commutes a b := by
  intro s
  funext i
  exact congrArg s (h i)

/-- Slide a move across a prefix of commuting moves. -/
theorem slide (s : State) (a : Move) (pre : List Move)
    (hc : ∀ b ∈ pre, Commutes a b) :
    run s (a :: pre) = run s (pre ++ [a]) := by
  induction pre generalizing s with
  | nil => rfl
  | cons b pre ih =>
    have hab := hc b (by simp)
    have hrest : ∀ c ∈ pre, Commutes a c := by
      intro c h
      exact hc c (by simp [h])
    change run (step (step s a) b) pre = _
    rw [hab s]
    change run (step s b) (a :: pre) = run (step s b) (pre ++ [a])
    exact ih (step s b) hrest

/-- If the incoming turn occurs in the source solution after commuting
moves, move it to the entrance and omit it from the remaining solution. -/
theorem removeBoundary (s : State) (a : Move) (pre post : List Move)
    (hc : ∀ b ∈ pre, Commutes a b)
    (done : goal (run s (pre ++ a :: post)))
    (len : (pre ++ a :: post).length ≤ 23) :
    within (step s a) 23 := by
  refine ⟨pre ++ post, ?_, ?_⟩
  · simp only [List.length_append, List.length_cons] at *
    omega
  · have h := slide s a pre hc
    have e : run (step s a) (pre ++ post) = run s (pre ++ a :: post) := by
      change run s ((a :: pre) ++ post) = _
      rw [run_append, h, ← run_append]
      simp
    rw [e]
    exact done

/-- Two turns in the same direction equal the inverse turn. -/
theorem doubleStep (s : State) (a : Move) :
    step (step s a) a = step s (inverse a) := by
  have h : ∀ m : Move, ∀ i : Site, src m (src m i) = src (inverse m) i := by
    decide +kernel
  funext i
  exact congrArg s (h a i)

/-- An inverse occurrence at the boundary combines with the incoming turn.
The intervening prefix must commute with the incoming turn. -/
theorem mergeBoundary (s : State) (a : Move) (pre post : List Move)
    (hc : ∀ b ∈ pre, Commutes a b)
    (done : goal (run s (pre ++ inverse a :: post)))
    (len : (pre ++ inverse a :: post).length ≤ 23) :
    within (step s a) 23 := by
  refine ⟨pre ++ a :: post, ?_, ?_⟩
  · simpa using len
  · have h := slide s a pre hc
    have e : run (step s a) (pre ++ a :: post) =
        run s (pre ++ inverse a :: post) := by
      change run s ((a :: pre) ++ (a :: post)) = _
      rw [run_append, h, ← run_append]
      simp only [List.append_assoc, List.singleton_append]
      rw [run_append s pre (a :: a :: post), run_append s pre (inverse a :: post)]
      change run (step (step (run s pre) a) a) post =
        run (step (run s pre) (inverse a)) post
      rw [doubleStep]
    rw [e]
    exact done

/-- Adjust a source word for an incoming turn, stopping at the first
matching face or at a noncommuting turn. -/
def adjust (a : Move) : List Move → Option (List Move)
  | [] => none
  | b :: w =>
    if b = a then some w
    else if b = inverse a then some (a :: w)
    else if SiteCommutes a b then (adjust a w).map (b :: ·)
    else none

/-- Every successful adjustment preserves the action and never lengthens
the source word. -/
theorem adjustSound (a : Move) (w : List Move) {v : List Move}
    (hv : adjust a w = some v) (s : State) :
    v.length ≤ w.length ∧ run (step s a) v = run s w := by
  induction w generalizing v s with
  | nil => simp [adjust] at hv
  | cons b w ih =>
    by_cases h₁ : b = a
    · subst b
      simp [adjust] at hv
      subst v
      exact ⟨by simp, rfl⟩
    · by_cases h₂ : b = inverse a
      · subst b
        simp [adjust, h₁] at hv
        subst v
        refine ⟨by simp, ?_⟩
        change run (step (step s a) a) w = run (step s (inverse a)) w
        rw [doubleStep]
      · by_cases h₃ : SiteCommutes a b
        · simp [adjust, h₁, h₂, h₃] at hv
          obtain ⟨u, hu, rfl⟩ := hv
          obtain ⟨hlen, heq⟩ := ih hu (step s b)
          refine ⟨by simpa using Nat.succ_le_succ hlen, ?_⟩
          change run (step (step s a) b) u = run (step s b) w
          rw [commutesOfSites h₃ s]
          exact heq
        · simp [adjust, h₁, h₂, h₃] at hv

theorem adjustedBoundary (s : State) (a : Move) (w : List Move)
    (len : w.length ≤ 23) (done : goal (run s w))
    {v : List Move} (hv : adjust a w = some v) :
    within (step s a) 23 := by
  obtain ⟨hl, he⟩ := adjustSound a w hv s
  exact ⟨v, Nat.le_trans hl len, he ▸ done⟩

/-- A source solution with a spare turn also certifies the neighbor. -/
theorem spareBoundary (s : State) (a : Move)
    (h : within s 22) : within (step s a) 23 := by
  obtain ⟨w, hw, hg⟩ := h
  refine ⟨inverse a :: w, by simp; omega, ?_⟩
  change goal (run (step (step s a) (inverse a)) w)
  rw [undo_step]
  exact hg

end Fto.Construct23

#print axioms Fto.Construct23.removeBoundary
#print axioms Fto.Construct23.mergeBoundary
#print axioms Fto.Construct23.adjustedBoundary
#print axioms Fto.Construct23.spareBoundary
