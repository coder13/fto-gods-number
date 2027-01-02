import Fto.CornerTable
import Fto.DiameterCertificate

/-! Packed certificates for all corners over one fixed noncorner body.
The existing corner table proves closure under every face turn. -/
namespace Fto.FamilyCertificate
open Fto.Sliced Fto.Fibre

def starts (b : State) (offset : Nat) : Rows := fun p =>
  if p < 24 then (cornerRows p >>> (8*offset)) % 256^256
  else ones 256 * b (Fin.ofNat 60 p)

private theorem byte_shift (x i o : Nat) :
    byte (x >>> (8*o)) i = byte x (o+i) := by
  simp only [byte, ← Nat.shiftRight_add, Nat.mul_add, Nat.add_comm (8*o) (8*i)]

private theorem byte_low (x i : Nat) (hi : i < 256) :
    byte (x % 256^256) i = byte x i := by
  apply Nat.eq_of_testBit_eq
  intro j
  simp only [byte, show 256 = 2^8 from rfl, ← Nat.pow_mul,
    Nat.testBit_mod_two_pow, Nat.testBit_shiftRight]
  by_cases hj : j < 8
  · simp [hj] <;> omega
  · simp [hj]

theorem start_lane (b : State) (bound : ∀ p, b p < 256)
    (o : Nat) (i : Fin 256) (hi : o + i.val < 11520) :
    lane (starts b o) i.val = join b (corner ⟨o+i.val,hi⟩) := by
  funext p
  by_cases h : p.val < 24
  · simp only [lane, starts, h, ↓reduceIte, join, corner]
    rw [byte_low _ _ i.isLt, byte_shift]
  · simp only [lane, starts, h, ↓reduceIte, join]
    have e : Fin.ofNat 60 p.val = p := Fin.ext (Nat.mod_eq_of_lt p.isLt)
    rw [e, byte_repeat i.isLt (bound p)]

theorem chunk (b : State) (bound : ∀ p, b p < 256)
    (o : Nat) (batch : Batch) (hs : batch.start = starts b o)
    (hc : batch.count = 256) (hg : good batch = true)
    (hl : batch.words.length ≤ 23) (i : Fin 256) (hi : o + i.val < 11520) :
    within (join b (corner ⟨o+i.val,hi⟩)) 23 := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at hg
  have h := replayBound batch hg.2 (⟨i.val, by omega⟩ : Fin batch.count)
  rw [hs, start_lane b bound o i hi] at h
  exact weaken h hl

theorem chunk_index (b : State) (bound : ∀ p, b p < 256)
    (k : Nat) (batch : Batch) (hs : batch.start = starts b (k*256))
    (hc : batch.count = 256) (hg : good batch = true)
    (hl : batch.words.length ≤ 23) (i : Fin 11520) (hi : i.val / 256 = k) :
    within (join b (corner i)) 23 := by
  let j : Fin 256 := ⟨i.val % 256, by omega⟩
  have he : k*256+j.val = i.val := by dsimp [j]; omega
  have h := chunk b bound (k*256) batch hs hc hg hl j (by omega)
  have e : (⟨k*256+j.val, by omega⟩ : Fin 11520) = i := Fin.ext he
  rwa [e] at h

/-- Once each packed chunk has been checked, closure of the corner table
extends the bound to every legal state with this body. -/
theorem family (b : State) (bound : ∀ p, b p < 60)
    (all : ∀ i : Fin 11520, within (join b (corner i)) 23)
    {s : State} (hs : legal s) (hb : sameBase s b) : within s 23 := by
  apply Fibre.reduce (B := fun t => t = b)
    (C := fun t => ∃ i, corner i = t) (n := 23) table
    (by intro t ht; subst t; exact bound)
    (fun t ht c hc => ?_) (Orbit.From.start rfl) hb hs
  subst t
  obtain ⟨i,rfl⟩ := hc
  exact all i

#print axioms family
end Fto.FamilyCertificate
