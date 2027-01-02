import TritOwnership
import ArrivalUnion

/-! Reuse ownership established at one physical trit layer. The transport is
    a change of coordinates, and its length is never treated as free. -/
namespace Fto.Construct23.TritAnchorOwner
open Fto TritOwnership ArrivalUnion
noncomputable section
attribute [local instance] Classical.propDecidable

def shiftFrom (a t : Fin 81) (s : State) :=
  run (run s (back (word a))) (word t)

theorem shift_anchor (a : Fin 81) (s : State) : shiftFrom a a s = s :=
  undo_right s (word a)

theorem shift_injective (a t : Fin 81) : Function.Injective (shiftFrom a t) := by
  intro s u h
  apply run_injective (back (word a))
  exact run_injective (word t) h

-- A common continuation transports the entire slice, including its holes.
theorem shift_mem (a t : Fin 81) (xs : List State) (s : State) :
    shiftFrom a t s ∈ xs.map (shiftFrom a t) ↔ s ∈ xs := by
  constructor
  · intro h
    obtain ⟨v, hv, he⟩ := List.mem_map.mp h
    exact (shift_injective a t he) ▸ hv
  · intro h
    exact List.mem_map.mpr ⟨s, h, rfl⟩

theorem shift_nd (a t : Fin 81) (xs : List State) (h : xs.Nodup) :
    (xs.map (shiftFrom a t)).Nodup :=
  FiniteImages.map_nodup _ _ h (fun _ _ _ _ e => shift_injective a t e)

variable {I K : Type} [DecidableEq K] (key : I → K)

/-- Equal keys must have equal full slices at the anchor. No freeness of
    symmetry actions is assumed. Every trit uses the same retained owners. -/
theorem owner_lift (a t : Fin 81) (is : List I) (slice : I → List State)
    (same : ∀ i ∈ is, ∀ j ∈ is, key i = key j → slice i = slice j) (s : State) :
    (∃ i ∈ FirstOwner.keep key is, shiftFrom a t s ∈ (slice i).map (shiftFrom a t)) ↔
      ∃ i ∈ is, shiftFrom a t s ∈ (slice i).map (shiftFrom a t) := by
  simp only [shift_mem]
  exact FirstOwner.coverage key is slice same s

theorem owner_holes (a t : Fin 81) (is : List I) (slice : I → List State)
    (same : ∀ i ∈ is, ∀ j ∈ is, key i = key j → slice i = slice j) (s : State) :
    (∀ i ∈ FirstOwner.keep key is, shiftFrom a t s ∉ (slice i).map (shiftFrom a t)) ↔
      ∀ i ∈ is, shiftFrom a t s ∉ (slice i).map (shiftFrom a t) := by
  constructor
  · intro h i hi hs
    obtain ⟨j, hj, he⟩ := FirstOwner.representative key is i hi
    have eq := same j (FirstOwner.subset key is hj) i hi he
    exact h j hj (eq.symm ▸ hs)
  · intro h i hi
    exact h i (FirstOwner.subset key is hi)

theorem pull_eq (a : Fin 81) (s : State) : Priced.pull a s = run s (back (word a)) := by
  apply TritOwnership.run_injective (word a)
  exact (Priced.undo_right s (word a)).trans (undo_right s (word a)).symm

-- All anchor rows share the same physical edge. Pulling them back
-- preserves that edge, so different destination trits are disjoint even
-- when the source slices have different owners.
theorem shift_separate (a t u : Fin 81) (s v base : State)
    (hs : Priced.agree s (run base (word a)))
    (hv : Priced.agree v (run base (word a)))
    (inj : ∀ i j, Projection.edge i → Projection.edge j → base i = base j → i = j)
    (eq : shiftFrom a t s = shiftFrom a u v) : t = u := by
  have eq' : run (Priced.pull a s) (word t) = run (Priced.pull a v) (word u) := by
    simpa only [pull_eq, shiftFrom] using eq
  exact separate (Priced.pull a s) (Priced.pull a v) base
    (Priced.common_pull a s base hs) (Priced.common_pull a v base hv) inj eq'

theorem layers_nd (a : Fin 81) (ts : List (Fin 81)) (xs : List State)
    (ht : ts.Nodup) (hx : xs.Nodup) (base : State)
    (edge : ∀ s ∈ xs, Priced.agree s (run base (word a)))
    (inj : ∀ i j, Projection.edge i → Projection.edge j → base i = base j → i = j) :
    (ts.flatMap fun t => xs.map (shiftFrom a t)).Nodup := by
  apply FiniteImages.flat_nodup
  · intro t _; exact shift_nd a t xs hx
  · intro t _ u _ ne x hx' y hy eq
    obtain ⟨s, hs, rfl⟩ := List.mem_map.mp hx'
    obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hy
    exact ne (shift_separate a t u s v base (edge s hs) (edge v hv) inj eq)
  · exact ht

theorem layers_count (a : Fin 81) (ts : List (Fin 81)) (xs : List State) :
    (ts.flatMap fun t => xs.map (shiftFrom a t)).length = ts.length * xs.length := by
  induction ts with
  | nil => simp
  | cons t ts ih => simp [List.length_flatMap, Nat.succ_mul] at *; omega

theorem shift_emit (a t : Fin 81) (s : State) :
    shiftFrom a t (run s (word a)) = run s (word t) := by
  exact congrArg (fun x => run x (word t)) (undo s (word a))

-- Pricing is a separate obligation for each transported slice. An actual
-- common continuation may be charged by its length. A shorter endpoint
-- certificate may instead be supplied via the hypothesis.
theorem priced_union (a t : Fin 81) (is : List I) (slice : I → List State)
    (n : Nat) (cost : ∀ i ∈ is, ∀ s ∈ slice i, within (shiftFrom a t s) n)
    (s : State) (h : ∃ i ∈ is, s ∈ (slice i).map (shiftFrom a t)) : within s n := by
  obtain ⟨i, hi, h⟩ := h
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp h
  exact cost i hi v hv

theorem priced_by_walk (a t : Fin 81) (s : State) (n : Nat)
    (h : within s n) :
    within (shiftFrom a t s) (n + (back (word a)).length + (word t).length) := by
  have e := within_run (within_run h (back (word a))) (word t)
  simpa only [shiftFrom, Nat.add_assoc] using e

#print axioms owner_lift
#print axioms owner_holes
#print axioms priced_union
#print axioms priced_by_walk
#print axioms layers_nd
#print axioms layers_count
#print axioms shift_emit
end
end Fto.Construct23.TritAnchorOwner
