import Fto.Refinement
import Fto.Transposed
import Fto.Mixed

namespace Fto.Physical.AllShapes
open Algebra Uniform Coverage KeyBatch Refinement

/-- The unrestricted failure union includes every missing 22-move
certificate, even for a ring normally assigned a 23-move budget. -/
def Certified (t : Table) (norm : Normalizers) : Prop :=
  ∀ y, balanced y → ∀ (k : RingId) (w : Fin 24),
    ¬ solves (k,norm w y) → y ∈ t.failures

theorem fromCounts {t : Table} {norm : Normalizers} (count : RingId → Colours → Nat)
    (complete : ∀ k y, count k y = 0 → solves (k,y))
    (union : ∀ y, balanced y → ∀ k w, count k (norm w y) ≠ 0 → y ∈ t.failures) :
    Certified t norm :=
  fun y hy k w bad => union y hy k w (fun h => bad (complete _ _ h))

/-- For each retained gather, an actual word and normalization may
depend on the input. There is no restriction on its ring. -/
def Routes (t : Table) (p : Plan) (state : Start) (norm : Normalizers) : Prop :=
  ∀ d ∈ p.routes, ∀ x c e, legal (state x (t.cornerInv c) e) →
    balanced (x ∘ d ∘ t.cornerInv c) ∧
    ∃ (word : List Move) (k : RingId) (w : Fin 24) (b : Block),
      word.length ≤ 10 ∧ Orbit.From (· = run (state x (t.cornerInv c) e) word)
        (run (keyState k (norm w (x ∘ d ∘ t.cornerInv c))) (turns b))

variable {t : Table} {p : Plan} {state : Start} {norm : Normalizers}

theorem routesOfRealizes
    (bal : ∀ d ∈ p.routes, ∀ x c e, legal (state x (t.cornerInv c) e) →
      balanced (x ∘ d ∘ t.cornerInv c))
    (words : ∀ d ∈ p.routes, ∃ q : Route, q.d = d ∧ Realizes state norm q ∧
      ∀ e, ∃ w, w ∈ q.choices e) : Routes t p state norm := by
  intro d hd x c e hs
  obtain ⟨q,rfl,real,choices⟩ := words d hd
  obtain ⟨w,hw⟩ := choices e
  obtain ⟨b,hb⟩ := real _ _ _ hs w hw
  exact ⟨bal _ hd x c e hs,q.word,q.shape e,w,b,q.budget,hb⟩

theorem escaped32 (cert : Certified t norm) (routes : Routes t p state norm)
    {x c d} (hd : d ∈ p.routes) (out : x ∘ d ∘ t.cornerInv c ∉ t.failures)
    (e : Lift) (hs : legal (state x (t.cornerInv c) e)) :
    within (state x (t.cornerInv c) e) 32 := by
  obtain ⟨hy,word,k,w,b,len,hb⟩ := routes d hd x c e hs
  have finish := Classical.byContradiction (fun bad => out (cert _ hy k w bad))
  exact prepend (RawOrbit.undo (legal_run hs word) hb (finish b)) (by omega)

theorem uniform32 (cert : Certified t norm) (routes : Routes t p state norm)
    (empty : ∀ j, sieve t p j = []) :
    ∀ x c, ∃ d ∈ p.routes, x ∘ d ∘ t.cornerInv c ∉ t.failures ∧
      ∀ e, legal (state x (t.cornerInv c) e) → within (state x (t.cornerInv c) e) 32 := by
  intro x c
  obtain ⟨d,hd,out⟩ := escape t p empty x c
  exact ⟨d,hd,out,escaped32 cert routes hd out⟩

theorem gpu32 (cert : Certified t norm) (routes : Routes t p state norm)
    (valid : ∀ d ∈ p.more, ∃ k : Perm, k.val = Transposed.gather p d)
    (bal : ∀ z ∈ t.failures, balanced z)
    (rows : Fin 30 → Colours → UInt32)
    (includeBit : ∀ y, balanced y → ∀ j, y ∘ (t.fixed j).inv ∈ t.failures →
      (rows (Transposed.wordOf j) y).toNat.testBit (j.val % 32) = true)
    (zero : ∀ y, balanced y → ∀ b, Transposed.wordIntersection p (rows b) y = 0) :
    ∀ x c, ∃ d ∈ p.routes, x ∘ d ∘ t.cornerInv c ∉ t.failures ∧
      ∀ e, legal (state x (t.cornerInv c) e) → within (state x (t.cornerInv c) e) 32 :=
  uniform32 (t := Transposed.exactTable t) cert routes
    (Transposed.words32 valid bal (fun b y => (rows b y).toNat) includeBit
      (fun y hy b => Transposed.wordZero (zero y hy b)))

/-- Only set bits in the final masks need pointwise proofs. A transfer
may use the actual shift of a partial key without proving all shifts. -/
theorem refined32 (cert : Certified t norm) (routes : Routes t p state norm)
    {qs : List Route} {miss : Route → Colours → Nat}
    (proofs : ∀ q ∈ qs, Realizes state norm q ∧ Sound norm miss q)
    (fallback : ∀ j z, z ∈ sieve t p j → ∀ r (e : Lift),
      let k := t.fixed j
      let a := t.rotation r
      let s := state (input p k a z) (inverseCorner k a) e
      (remaining qs miss p k a z).testBit e.val = true → legal s → Mixed.transferred s) :
    ∀ x c e, legal (state x (t.cornerInv c) e) → within (state x (t.cornerInv c) e) 32 := by
  intro x c e hs
  rcases splitPair t p x c with ⟨d,hd,out⟩ | ⟨j,z,hz,r,hx,hc⟩
  · exact escaped32 cert routes hd out e hs
  rw [hx,hc] at hs ⊢
  cases h : (remaining qs miss p (t.fixed j) (t.rotation r) z).testBit e.val with
  | false => exact cleared32 proofs p _ _ z e h hs
  | true => exact Mixed.transfer32 (fallback j z hz r e h hs)

end Fto.Physical.AllShapes
