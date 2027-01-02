import Fto.Lower.FixedCenterAlignment

/-! Sufficient conditions for a shared-conjugator piece certificate.
    The hypotheses on concrete banks and targets must be checked separately. -/
namespace Fto.Lower.ParallelPieceLoops
open Fto Fto.Lower.FixedCenterAlignment

abbrev corner (i : Site) : Prop := i.val < 24
abbrev edge (i : Site) : Prop := 24 ≤ i.val ∧ i.val < 36
abbrev centre (i : Site) : Prop := 36 ≤ i.val

theorem corner_closed : ∀ m i, corner i → corner (src m i) := by decide +kernel
theorem centre_closed : ∀ m i, centre i → centre (src m i) := by decide +kernel

/-- Moves preserve equality of colours on an invariant set of sites. -/
theorem local_run (P : Site → Prop)
    (closed : ∀ m i, P i → P (src m i))
    (a b : State) (eq : ∀ i, P i → a i = b i) (w : List Move) :
    ∀ i, P i → run a w i = run b w i := by
  induction w generalizing a b with
  | nil => exact eq
  | cons m w ih =>
    change ∀ i, P i → run (step a m) w i = run (step b m) w i
    apply ih
    intro i hi
    exact eq _ (closed m i hi)

def mix (b : State) (e c : List Move) : State := fun i =>
  if corner i then run b c i else if edge i then run b e i else b i

/-- An edge loop and a corner loop can be composed at a configuration
    where both restore its centre colours. The other piece class is
    fixed pointwise by each loop. -/
theorem merge (b : State) (e c : List Move)
    (ec : ∀ i, corner i → run b e i = b i)
    (ce : ∀ s i, edge i → run s c i = s i)
    (ez : ∀ i, centre i → run b e i = b i)
    (cz : ∀ i, centre i → run b c i = b i) :
    run b (e ++ c) = mix b e c := by
  funext i
  rw [run_append]
  by_cases hc : corner i
  · simp only [mix, if_pos hc]
    exact local_run corner corner_closed (run b e) b ec c i hc
  by_cases he : edge i
  · simp only [mix, if_neg hc, if_pos he]
    exact ce _ _ he
  · have hz : centre i := by
      unfold corner at hc
      unfold edge at he
      unfold centre
      omega
    simp only [mix, if_neg hc, if_neg he]
    exact (local_run centre centre_closed (run b e) b ez c i hz).trans (cz i hz)

/-- The two loops may also change the centre colours separately. It
    suffices that the forward edge loop and backward corner loop agree
    on the intermediate centre colouring. -/
theorem mergeJoint (b : State) (e c : List Move)
    (ec : ∀ i, corner i → run b e i = b i)
    (ce : ∀ s i, edge i → run s c i = s i)
    (join : ∀ i, centre i → run b e i = run b (back c) i) :
    run b (e ++ c) = mix b e c := by
  funext i
  rw [run_append]
  by_cases hc : corner i
  · simp only [mix, if_pos hc]
    exact local_run corner corner_closed (run b e) b ec c i hc
  by_cases he : edge i
  · simp only [mix, if_neg hc, if_pos he]
    exact ce _ _ he
  · have hz : centre i := by
      unfold corner at hc
      unfold edge at he
      unfold centre
      omega
    simp only [mix, if_neg hc, if_neg he]
    have h := local_run centre centre_closed (run b e) (run b (back c)) join c i hz
    rwa [run_front] at h

/-- Match the entire mixed configuration after a shared opening.
    The returned solution charges the opening in both directions. -/
theorem lift (x f : State) (g e c : List Move) (n : Nat)
    (frame : goal f)
    (ec : ∀ i, corner i → run (run f g) e i = run f g i)
    (ce : ∀ s i, edge i → run s c i = s i)
    (ez : ∀ i, centre i → run (run f g) e i = run f g i)
    (cz : ∀ i, centre i → run (run f g) c i = run f g i)
    (matchPieces : run x g = mix (run f g) e c)
    (cost : 2*g.length + e.length + c.length ≤ n) :
    within x n := by
  have h : run x g = run (run f g) (e ++ c) :=
    matchPieces.trans (merge (run f g) e c ec ce ez cz).symm
  refine ⟨g ++ back (e ++ c) ++ back g, ?_, ?_⟩
  · simp only [back, List.length_append, List.length_map, List.length_reverse]
    omega
  · rw [run_append, run_append, h, run_back, run_back]
    exact frame

/-- Costed lifting with a jointly restored centre colouring. -/
theorem liftJoint (x f : State) (g e c : List Move) (n : Nat)
    (frame : goal f)
    (ec : ∀ i, corner i → run (run f g) e i = run f g i)
    (ce : ∀ s i, edge i → run s c i = s i)
    (join : ∀ i, centre i → run (run f g) e i = run (run f g) (back c) i)
    (matchPieces : run x g = mix (run f g) e c)
    (cost : 2*g.length + e.length + c.length ≤ n) : within x n := by
  have h : run x g = run (run f g) (e ++ c) :=
    matchPieces.trans (mergeJoint (run f g) e c ec ce join).symm
  refine ⟨g ++ back (e ++ c) ++ back g, ?_, ?_⟩
  · simp only [back, List.length_append, List.length_map, List.length_reverse]
    omega
  · rw [run_append, run_append, h, run_back, run_back]
    exact frame

/-- A centre alignment may be charged before the shared piece certificate. -/
theorem afterAlignment (x f : State) (u g e c : List Move) (n : Nat)
    (frame : goal f)
    (ec : ∀ i, corner i → run (run f g) e i = run f g i)
    (ce : ∀ s i, edge i → run s c i = s i)
    (ez : ∀ i, centre i → run (run f g) e i = run f g i)
    (cz : ∀ i, centre i → run (run f g) c i = run f g i)
    (matchPieces : run (run x u) g = mix (run f g) e c)
    (cost : u.length + 2*g.length + e.length + c.length ≤ n) :
    within x n := by
  have h : within (run x u) (2*g.length + e.length + c.length) :=
    lift (run x u) f g e c _ frame ec ce ez cz matchPieces (Nat.le_refl _)
  exact prepend h (by omega)

/-- Charge a preliminary alignment followed by a joint-centre certificate. -/
theorem afterAlignmentJoint (x f : State) (u g e c : List Move) (n : Nat)
    (frame : goal f)
    (ec : ∀ i, corner i → run (run f g) e i = run f g i)
    (ce : ∀ s i, edge i → run s c i = s i)
    (join : ∀ i, centre i → run (run f g) e i = run (run f g) (back c) i)
    (matchPieces : run (run x u) g = mix (run f g) e c)
    (cost : u.length + 2*g.length + e.length + c.length ≤ n) :
    within x n := by
  have h : within (run x u) (2*g.length + e.length + c.length) :=
    liftJoint (run x u) f g e c _ frame ec ce join matchPieces (Nat.le_refl _)
  exact prepend h (by omega)

#print axioms mergeJoint
#print axioms liftJoint
#print axioms merge
#print axioms lift
#print axioms afterAlignment
#print axioms afterAlignmentJoint

end Fto.Lower.ParallelPieceLoops
