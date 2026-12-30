import Fto.Model

/-! Shortest solutions can be searched with the native C++ face ordering.
All equations act on arbitrary states, including indistinguishable centres. -/
namespace Fto.Lower

def face (m : Move) := m.val % 8

/-- R/BL, L/BR, U/D, F/B, each listed with the larger face first. -/
def descending (a b : Move) : Bool :=
  match face a, face b with
  | 7, 0 | 6, 1 | 3, 2 | 5, 4 => true
  | _, _ => false

def allow (a b : Move) : Bool := face a != face b && !descending a b

def normal (w : List Move) : Prop :=
  ∀ p a b q, w = p ++ a :: b :: q → allow a b = true

private theorem same : ∀ a b : Move, face a = face b → b = a ∨ b = inverse a := by
  decide +kernel

private theorem drops : ∀ a b, descending a b = true → face b < face a := by
  decide +kernel

set_option maxHeartbeats 8000000 in
private theorem commute : ∀ a b, descending a b = true →
    ∀ i, src a (src b i) = src b (src a i) := by
  decide +kernel

set_option maxHeartbeats 10000000 in
/-- The same acceptance bits as a direct permutation comparison in the
table generator, including the inverse move codes. -/
theorem allow_table : ∀ a b : Move,
    allow a b = ((face a != face b) &&
      (decide (face a < face b) || !(decide (∀ i, src a (src b i) = src b (src a i))))) := by
  decide +kernel

private theorem square (s : State) (a : Move) : step (step s a) a = step s (inverse a) := by
  have h := undo_step (step (step s a) a) a
  rw [triple_step] at h
  exact h.symm

theorem minimum {P : Nat → Prop} {n : Nat} (h : P n) :
    ∃ k, P k ∧ ∀ j, P j → k ≤ j := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases e : ∃ j, j < n ∧ P j
    · obtain ⟨j,lt,p⟩ := e
      exact ih j lt p
    · exact ⟨n,h,fun j p => Nat.le_of_not_lt fun lt => e ⟨j,lt,p⟩⟩

/-- Swapping an inverted pair strictly reduces this tie breaker. -/
private def cost : List Move → Nat
  | [] => 0
  | m :: w => face m * (w.length + 1) + cost w

private theorem swap (p : List Move) (a b : Move) (q : List Move)
    (h : descending a b = true) :
    cost (p ++ b :: a :: q) < cost (p ++ a :: b :: q) := by
  induction p with
  | nil =>
    have := drops a b h
    simp only [List.nil_append, cost, List.length_cons, Nat.mul_succ]
    omega
  | cons m p ih =>
    simp only [List.cons_append, cost, List.length_append, List.length_cons]
    omega

/-- Normalize without changing the target, so even a specific frame is preserved. -/
theorem normalize (s : State) (w : List Move) :
    ∃ v, v.length ≤ w.length ∧ run s v = run s w ∧ normal v := by
  let P := fun n => ∃ v : List Move, v.length = n ∧ run s v = run s w
  obtain ⟨n,⟨u,ul,ue⟩,least⟩ := minimum (P := P) (n := w.length) ⟨w,rfl,rfl⟩
  let Q := fun k => ∃ v : List Move, cost v = k ∧ v.length = n ∧ run s v = run s w
  obtain ⟨k,⟨v,vk,vl,ve⟩,best⟩ := minimum (P := Q) (n := cost u) ⟨u,rfl,ul,ue⟩
  refine ⟨v,vl ▸ ?_,ve,?_⟩
  · exact least _ ⟨w,rfl,rfl⟩
  intro p a b q e
  subst v
  rw [List.length_append, List.length_cons, List.length_cons] at vl
  rw [run_append] at ve
  change run (step (step (run s p) a) b) q = run s w at ve
  by_cases eq : face a = face b
  · rcases same a b eq with rfl | rfl
    · rw [square] at ve
      have l := least _ ⟨p ++ inverse b :: q,rfl,by rw [run_append]; exact ve⟩
      simp only [List.length_append,List.length_cons] at l
      omega
    · rw [undo_step] at ve
      have l := least _ ⟨p ++ q,rfl,by rw [run_append]; exact ve⟩
      rw [List.length_append] at l
      omega
  by_cases desc : descending a b = true
  · have c : step (step (run s p) a) b = step (step (run s p) b) a :=
      funext fun i => congrArg (run s p) (commute a b desc i)
    rw [c] at ve
    have l := best _ ⟨p ++ b :: a :: q,rfl,by simpa using vl,by rw [run_append]; exact ve⟩
    exact False.elim ((Nat.not_lt_of_ge l) (vk ▸ swap p a b q desc))
  simp [allow, eq, desc]

end Fto.Lower
