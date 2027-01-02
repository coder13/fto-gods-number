import Fto.Lower.HalfPrune

/-! Cut an axis stream at the shell, looking from its midpoint toward
the endpoint. Retain the same final axis even if we reorder its turns.
No particular quotient, canonicalizer or choice of predecessor is fixed.
All turns in the statements are in the frame before the final streamed
move. An implementation must pull the inward move through any intervening
canonicalization and terminal tie. -/
namespace Fto.Lower.AxisInward
open HalfPrune SharedShell
variable {Q : Type} {E : Q → Q → Prop} {key : State → Q}
  {x : State} {n : Nat} {v : Q}

def axis (a b : Move) := face a = face b ∨ Opp a b
instance (a b : Move) : Decidable (axis a b) := by unfold axis; infer_instance

private theorem prependEdge (edge : ∀ y m, legal y → E (key y) (key (step y m)))
    (hx : legal x) (a : Move) (w : Walk E (key (step x a)) n v) :
    Walk E (key x) (n+1) v := by
  rw [Nat.add_comm]
  exact Walk.join (.snoc .nil (edge x a hx)) w

private theorem distinct (edge : ∀ y m, legal y → E (key y) (key (step y m)))
    (hx : legal x) (h : Shell E (key x) (n+2) v) (a b : Move)
    (w : Walk E (key (step (step x a) b)) n v) : face a ≠ face b := by
  intro eq
  have same : ∀ a b, face a = face b → b = a ∨ b = inverse a := by decide +kernel
  rcases same a b eq with rfl|rfl
  · rw [double_step] at w
    exact h.2 _ (by omega : n+1 < n+2) (prependEdge edge hx _ w)
  · rw [undo_step] at w
    exact h.2 n (by omega) w

set_option maxHeartbeats 8000000 in
private theorem commute {a b : Move} (h : Opp a b) :
    step (step x a) b = step (step x b) a := by
  have eq : ∀ a b, Opp a b → ∀ i, src a (src b i) = src b (src a i) := by decide +kernel
  exact funext fun i => congrArg x (eq a b h i)

/-- Pick a shortest final arc on the prescribed axis. All inward moves
of the selected shell row avoid its face. If any is opposite, that arc
must be low-first. The preceding off-axis constraint is unchanged. -/
theorem select (edge : ∀ y m, legal y → E (key y) (key (step y m)))
    (hx : legal x) (h : Shell E (key x) (n+2) v) (m : Move)
    (w : Walk E (key (step x m)) (n+1) v) :
    ∃ a, axis m a ∧ Shell E (key (step x a)) (n+1) v ∧
      ∀ b, Walk E (key (step (step x a) b)) n v →
        face a ≠ face b ∧ (Opp a b → low a) := by
  let P := fun k => ∃ a, face a = k ∧ axis m a ∧ Walk E (key (step x a)) (n+1) v
  have pm : P (face m) := ⟨m,rfl,.inl rfl,w⟩
  obtain ⟨_,⟨a,rfl,ma,u⟩,least⟩ := minimum pm
  refine ⟨a,ma,⟨u,?_⟩,?_⟩
  · intro j hj path
    exact h.2 (j+1) (by omega) (prependEdge edge hx a path)
  · intro b t
    refine ⟨distinct edge hx h a b t,?_⟩
    intro ab
    have mb := (by decide +kernel : ∀ m a b, axis m a → Opp a b → axis m b) m a b ma ab
    rw [commute ab] at t
    have le := least _ ⟨b,rfl,mb,prependEdge edge (legal_run hx [b]) a t⟩
    exact (by unfold low; decide +kernel : ∀ a b, Opp a b → face a ≤ face b → low a) a b ab le

/-- If two streamed turns already occupy that run, neither face
can occur on the next step of any shortest continuation. -/
theorem pair (edge : ∀ y m, legal y → E (key y) (key (step y m)))
    (hx : legal x) (h : Shell E (key x) (n+3) v) {p a b : Move} (pa : Opp p a)
    (w : Walk E (key (step (step (step x p) a) b)) n v) :
    ¬ axis a b := by
  have tail : Shell E (key (step x p)) (n+2) v := by
    refine ⟨prependEdge edge (legal_run hx [p]) a (prependEdge edge (legal_run hx [p,a]) b w),?_⟩
    intro j hj path
    exact h.2 (j+1) (by omega) (prependEdge edge hx p path)
  rintro (same|ab)
  · exact distinct edge (legal_run hx [p]) tail a b w same
  · rw [commute ab] at w
    have eq := (by decide +kernel : ∀ p a b, Opp p a → Opp a b → face p = face b) p a b pa ab
    exact distinct edge hx h p b (prependEdge edge (legal_run hx [p,b]) a w) eq

end Fto.Lower.AxisInward
