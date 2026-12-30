import Fto.DeepUniform

namespace Fto.Physical.DeepShort
open Uniform Refinement Transposed SingleSide DeepUniform Coverage KeyBatch

/-- Each initial gather must reach a short key under some normalization. -/
def Routes (t : Table) (p : Plan) (state : Start) (norm : Normalizers) : Prop :=
  ∀ d ∈ p.routes, ∀ x c e, legal (state x (t.cornerInv c) e) →
    Entrance norm (state x (t.cornerInv c) e) (x ∘ d ∘ t.cornerInv c)

variable {u : State} {t : Table} {state : Start} {norm : Normalizers}
  {p : Plan} {rows : Rows} {qs : List Route} {miss : Route → Colours → Nat}

/-- Refine only scattered live bits, clearing every lift for every rotation. -/
def Cleared (t : Table) (p : Plan) (rows : Rows) (qs : List Route)
    (miss : Route → Colours → Nat) : Prop :=
  ∀ j z, z ∈ t.failures → live p rows j (z ∘ (t.fixed j).val) = true →
    ∀ r, remaining qs miss p (t.fixed j) (t.rotation r) z = 0

theorem fibre32 (decode : Decodes u t state) (cert : Uniform.Covers t norm)
    (routes : Routes t p state norm) (scatter : Scatter t rows)
    (proofs : ∀ q ∈ qs, Realizes state norm q ∧ Sound norm miss q)
    (zero : Cleared t p rows qs miss) : Fibre32 u := by
  apply ofStarts (t := t) (state := state) decode
  apply Refinement.refined32 (t := exactTable t) cert p state routes proofs
  intro j z hit
  obtain ⟨hz,bit⟩ := captured (p := p) scatter hit
  exact zero j z hz bit

theorem empty32 (decode : Decodes u t state) (cert : Uniform.Covers t norm)
    (routes : Routes t p state norm) (scatter : Scatter t rows)
    (zero : ∀ j z, z ∈ t.failures → live p rows j (z ∘ (t.fixed j).val) = false) :
    Fibre32 u := by
  apply fibre32 decode cert routes scatter (qs := []) (miss := fun _ _ => 0) (by simp)
  intro j z hz bit
  rw [zero j z hz] at bit
  contradiction

/-- Refinement may use any shape certified at 22, even when the first
sieve only covers short keys. -/
theorem database32 (decode : Decodes u t state) (cert : Uniform.Covers t norm)
    (routes : Routes t p state norm) (scatter : Scatter t rows)
    (db : Colours → Nat)
    (complete : ∀ y (k : RingId), (db y).testBit k.val = true → solves (k,y))
    (words : ∀ q ∈ qs, Realizes state norm q)
    (test : ∀ q ∈ qs, ∀ y (e : Lift), (q.choices e).all (fun w =>
      !(db (norm w y)).testBit (q.shape e).val) = true →
      (miss q y).testBit e.val = true)
    (zero : Cleared t p rows qs miss) : Fibre32 u :=
  fibre32 decode cert routes scatter
    (fun q hq => ⟨words q hq,fromDatabase db complete (test q hq)⟩) zero

end Fto.Physical.DeepShort
