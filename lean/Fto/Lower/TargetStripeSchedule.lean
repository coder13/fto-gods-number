import Fto.Lower.TargetSchedule
import Fto.Lower.TargetOwnership

/-! Streaming body-major schedule. Each body has exactly cornerCount slots.
Ownership is a function of the body index, so a worker can enumerate only
its own bodies and all of their corners without scanning rawCount entries. -/
namespace Fto.Lower.TargetStripeSchedule
open Fto.Lower.TargetSchedule

def bodyCount : Nat := edgeCount * (colourCount * colourCount)

def body (e : Fin edgeCount) (a b : Fin colourCount) : Fin bodyCount :=
  ⟨pack e ⟨pack a b, pack_lt a b⟩, pack_lt e _⟩

def slot (d : Fin bodyCount) (c : Fin cornerCount) : Nat := pack d c

theorem index_slot (e : Fin edgeCount) (a b : Fin colourCount)
    (c : Fin cornerCount) : index e a b c = slot (body e a b) c := rfl

theorem slot_bound (d : Fin bodyCount) (c : Fin cornerCount) :
    slot d c < rawCount := pack_lt d c

theorem slot_body (d : Fin bodyCount) (c : Fin cornerCount) :
    slot d c / cornerCount = d.val := pack_div d c

theorem slot_corner (d : Fin bodyCount) (c : Fin cornerCount) :
    slot d c % cornerCount = c.val := pack_mod d c

def owner {n : Nat} (hn : 0 < n) (d : Fin bodyCount) : Fin n :=
  ⟨d.val % n, Nat.mod_lt _ hn⟩

def inStripe {n : Nat} (j : Fin n) (i : Nat) : Prop :=
  i < rawCount ∧ i / cornerCount % n = j.val

theorem slot_owned {n : Nat} (hn : 0 < n) (d : Fin bodyCount)
    (c : Fin cornerCount) : inStripe (owner hn d) (slot d c) :=
  ⟨slot_bound d c, by rw [slot_body]; rfl⟩

/-- Every raw index belongs to exactly one body stripe. -/
theorem stripe_unique {n i : Nat} (hn : 0 < n) (hi : i < rawCount) :
    ∃ j : Fin n, inStripe j i ∧ ∀ k, inStripe k i → k = j := by
  refine ⟨⟨i / cornerCount % n, Nat.mod_lt _ hn⟩, ⟨hi, rfl⟩, ?_⟩
  intro k hk
  exact Fin.ext hk.2.symm

/-- Decode an index directly into the body and its corner. -/
theorem slot_surjective (i : Nat) (hi : i < rawCount) :
    ∃ d : Fin bodyCount, ∃ c : Fin cornerCount, slot d c = i :=
  unpack (show 0 < cornerCount by decide) hi

/-- A worker that certifies all corners of its owned bodies covers every
canonical target when combined with the other workers. -/
theorem stripe_coverage {n : Nat} (hn : 0 < n) (cert : Nat → Prop)
    (checked : ∀ (j : Fin n) (d : Fin bodyCount) (c : Fin cornerCount),
      inStripe j (slot d c) → cert (slot d c))
    (i : Nat) (hi : i < rawCount) : cert i := by
  obtain ⟨d, c, h⟩ := slot_surjective i hi
  have hc := checked (owner hn d) d c (slot_owned hn d c)
  exact h ▸ hc

/-- Sparse producer receipts may overlap. A target is certified when any
producer supplies valid evidence. Reordering or repeating producers cannot
change coverage. -/
def witnessed (valid : Nat → Nat → Prop) (sources : List Nat) (i : Nat) : Prop :=
  ∃ s, s ∈ sources ∧ valid s i

theorem witnessed_mono {valid : Nat → Nat → Prop} {a b : List Nat}
    (h : ∀ s, s ∈ a → s ∈ b) {i : Nat} :
    witnessed valid a i → witnessed valid b i := by
  rintro ⟨s, hs, hv⟩
  exact ⟨s, h s hs, hv⟩

theorem witnessed_sound {valid : Nat → Nat → Prop} {sources : List Nat}
    {cert : Nat → Prop} (sound : ∀ s i, valid s i → cert i) {i : Nat}
    (h : witnessed valid sources i) : cert i := by
  obtain ⟨s, _, hv⟩ := h
  exact sound s i hv

#print axioms stripe_unique
#print axioms slot_surjective
#print axioms stripe_coverage
#print axioms witnessed_sound
end Fto.Lower.TargetStripeSchedule
