import FixedBodyPortfolio

/-! A body-preserving physical word induces a map on the entire corner
    catalogue. Its action is checked once per word, independently of the
    base. Repeated center colors are allowed by the base guard. -/
namespace Fto.Construct23.CornerTransport
open Fto Fto.Fibre Fto.Construct23.MixedCornerBank
set_option maxRecDepth 100000
set_option maxHeartbeats 0
noncomputable section

private theorem corner_src : ∀ (m : Move) (i : Site), i.val < 24 →
    (src m i).val < 24 := by decide +kernel

theorem corners_run {s t : State} (h : sameCorners s t) (w : List Move) :
    sameCorners (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    exact ih (fun i hi => h (src m i) (corner_src m i hi))

theorem closed (w : List Move) (i : Fin 11520) :
    ∃ j : Fin 11520, sameCorners (run (corner i) w) (corner j) := by
  induction w generalizing i with
  | nil => exact ⟨i,fun _ _ => rfl⟩
  | cons m w ih =>
    obtain ⟨d,⟨j,rfl⟩,hj⟩ := table.closed _ ⟨i,rfl⟩ m
    obtain ⟨k,hk⟩ := ih j
    exact ⟨k,fun p hp => ((corners_run hj w) p hp).trans (hk p hp)⟩

def advance (w : List Move) (i : Fin 11520) : Fin 11520 :=
  Classical.choose (closed w i)

theorem advance_spec (w : List Move) (i : Fin 11520) :
    sameCorners (run (corner i) w) (corner (advance w i)) :=
  Classical.choose_spec (closed w i)

/-- It is enough to preserve the actual base readings, even if the
    underlying labelled sites are permuted among equal colors. -/
def preserves (body : State) (w : List Move) : Prop :=
  ∀ i : Site, 24 ≤ i.val → 24 ≤ (pull w i).val ∧ body (pull w i) = body i

theorem fixed_preserves (body : State) (w : List Move) (h : fixed w) :
    preserves body w := by
  intro i hi
  rw [h i hi]
  exact ⟨hi,rfl⟩

/-- A supplied rank map can be checked on the corner table alone.
    The same certificate then works for every base passing the guard. -/
theorem rank_eq (body : State) (w : List Move) (h : preserves body w)
    (i j : Fin 11520)
    (hc : sameCorners (run (corner i) w) (corner j)) :
    run (join body (corner i)) w = join body (corner j) := by
  have hi : sameCorners (join body (corner i)) (corner i) := by
    intro p hp
    simp only [join, hp, ↓reduceIte]
  funext p
  by_cases hp : p.val < 24
  · have hh := ((corners_run hi w) p hp).trans (hc p hp)
    simpa only [join, hp, ↓reduceIte] using hh
  · have hh := h p (by omega)
    rw [read_pull]
    simp only [join, hp, ↓reduceIte]
    simp only [show ¬ (pull w p).val < 24 by omega, ↓reduceIte]
    exact hh.2

/-- The same corner index map works for every base that passes the
    physical color guard. There is no per-base corner replay. -/
theorem advance_eq (body : State) (w : List Move) (h : preserves body w)
    (i : Fin 11520) :
    run (join body (corner i)) w = join body (corner (advance w i)) :=
  rank_eq body w h i _ (advance_spec w i)

/-- A charged body-preserving exit can use any sound destination
    corner catalogue at the remaining budget. -/
theorem exit_sound (body : State) (w : List Move) (h : preserves body w)
    (i : Fin 11520) {k : Nat} (cost : w.length ≤ k)
    (dest : within (join body (corner (advance w i))) (k - w.length)) :
    within (join body (corner i)) k := by
  rw [← advance_eq body w h i] at dest
  exact prepend dest (by omega)

/-- Pull back a budgeted destination catalogue along each body-preserving
    word. This computes the rank action once per word, not once per body. -/
def hit {E : Type} (words : E → List Move) (known : Nat → Fin 11520 → Prop)
    (k : Nat) (i : Fin 11520) (e : E) : Prop :=
  (words e).length ≤ k ∧ known (k - (words e).length) (advance (words e) i)

def missing {E : Type} (words : E → List Move)
    (known : Nat → Fin 11520 → Prop) (k : Nat) (i : Fin 11520) : Prop :=
  ∀ e, ¬ hit words known k i e

theorem hit_sound {E : Type} (body : State) (words : E → List Move)
    (known : Nat → Fin 11520 → Prop)
    (guard : ∀ e, preserves body (words e))
    (sound : ∀ d i, legal (join body (corner i)) → known d i →
      within (join body (corner i)) d)
    {k : Nat} {i : Fin 11520} {e : E}
    (hl : legal (join body (corner i))) (h : hit words known k i e) :
    within (join body (corner i)) k := by
  obtain ⟨hc,hk⟩ := h
  have hl' := legal_run hl (words e)
  rw [advance_eq body _ (guard e) i] at hl'
  exact exit_sound body (words e) (guard e) i hc (sound _ _ hl' hk)

/-- An exact fixed-body obligation after any number of charged exits.
    Every unhit legal rank still needs a direct solution. -/
theorem criterion {E : Type} (body : State) (words : E → List Move)
    (known : Nat → Fin 11520 → Prop) (k : Nat)
    (guard : ∀ e, preserves body (words e))
    (sound : ∀ d i, legal (join body (corner i)) → known d i →
      within (join body (corner i)) d) :
    (∀ i, legal (join body (corner i)) → missing words known k i →
      within (join body (corner i)) k) ↔
    ∀ s, legal s → sameBase s body → within s k := by
  classical
  constructor
  · intro rest
    apply (Fto.Construct23.FixedBodyCriterion.exactCriterion body k).mp
    intro i hi
    by_cases h : missing words known k i
    · exact rest i hi h
    · obtain ⟨e,he⟩ := Classical.byContradiction
        (show ¬¬ ∃ e, hit words known k i e from fun hn => h (fun e he => hn ⟨e,he⟩))
      exact hit_sound body words known guard sound hi he
  · intro all i hi _
    apply all _ hi
    intro p hp
    unfold join
    simp only [show ¬ p.val < 24 by omega, ↓reduceIte]

#print axioms criterion
#print axioms hit_sound
#print axioms closed
#print axioms rank_eq
#print axioms advance_eq
#print axioms exit_sound
end
end Fto.Construct23.CornerTransport
