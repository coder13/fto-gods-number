import Fto.Lower.Orbit
import Fto.Lower.TargetSlackSym

/-! Finite canonicalization of the concrete move-preserving symmetry orbit.
The rank may be chosen to match a particular native enumeration. -/
namespace Fto.Lower.PhysicalNormalizer
set_option maxRecDepth 8192
set_option maxHeartbeats 16000000
open Fto
abbrev Bounded := Fto.Lower.Bounded
abbrev Related := Fto.Lower.Related

/-- A base-60 encoding of the bounded physical state. The value is a
rank for comparison only, not the compressed native schedule index. -/
def digits : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n+1, f => f 0 + 60 * digits n (fun i => f (i+1))

theorem digitsInjective (n : Nat) (f g : Nat → Nat)
    (hf : ∀ i, i < n → f i < 60) (hg : ∀ i, i < n → g i < 60)
    (eq : digits n f = digits n g) : ∀ i, i < n → f i = g i := by
  induction n generalizing f g with
  | zero => intro i hi; omega
  | succ n ih =>
    have e : f 0 + 60 * digits n (fun i => f (i+1)) =
        g 0 + 60 * digits n (fun i => g (i+1)) := eq
    have f0 := hf 0 (by omega)
    have g0 := hg 0 (by omega)
    have h0 : f 0 = g 0 := by
      have h := congrArg (· % 60) e
      simpa only [Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt f0,
        Nat.mod_eq_of_lt g0] using h
    have ht : digits n (fun i => f (i+1)) = digits n (fun i => g (i+1)) := by
      have h := congrArg (· / 60) e
      simpa only [Nat.add_mul_div_left _ _ (by decide : 0 < 60),
        Nat.div_eq_of_lt f0, Nat.div_eq_of_lt g0, Nat.zero_add] using h
    have tail := ih (fun i => f (i+1)) (fun i => g (i+1))
      (fun i hi => hf _ (by omega)) (fun i hi => hg _ (by omega)) ht
    intro i hi
    cases i with
    | zero => exact h0
    | succ i => exact tail i (by omega)

def rank (s : State) : Nat := digits 60 (fun i => s (Fin.ofNat 60 i))

theorem rankInjective (s t : State) (hs : Bounded s) (ht : Bounded t)
    (h : rank s = rank t) : s = t := by
  funext i
  have e := digitsInjective 60 (fun j => s (Fin.ofNat 60 j))
    (fun j => t (Fin.ofNat 60 j)) (fun j _ => hs _) (fun j _ => ht _) h i.val i.isLt
  have hi : Fin.ofNat 60 i.val = i := Fin.ext (Nat.mod_eq_of_lt i.isLt)
  simpa only [hi] using e

def indices : List Symmetry.Index :=
  (List.finRange 12).flatMap fun r => (List.finRange 48).map fun c => (r,c)

theorem mem_indices (a : Symmetry.Index) : a ∈ indices := by
  rcases a with ⟨r,c⟩
  exact List.mem_flatMap.mpr ⟨r, List.mem_finRange r,
    List.mem_map.mpr ⟨c, List.mem_finRange c, rfl⟩⟩

private theorem nonempty : indices ≠ [] := List.ne_nil_of_mem (mem_indices (0,0))

theorem relatedBounded {s t : State} (hs : Bounded s) (h : Related s t) :
    Bounded t := by
  induction h with
  | start e => exact e.symm ▸ hs
  | change k _ ih => exact Fto.Lower.bounded_act k ih

def best (rank : State → Nat) (s : State) : Symmetry.Index :=
  indices.minOn (fun a => rank (Symmetry.act a s)) nonempty

def normal (rank : State → Nat) (s : State) : State :=
  Symmetry.act (best rank s) s

theorem normalRelated {s : State} (hs : Bounded s) (rank : State → Nat) :
    Related s (normal rank s) :=
  Symmetry.generated hs _

theorem normalBounded {s : State} (hs : Bounded s) (rank : State → Nat) :
    Bounded (normal rank s) := relatedBounded hs (normalRelated hs rank)

/-- A transporter exists in the required direction for physical coverage. -/
theorem transport {s : State} (hs : Bounded s) (rank : State → Nat) :
    ∃ a : Symmetry.Index, s = Symmetry.act a (normal rank s) := by
  have h := Fto.Lower.symm hs (normalRelated hs rank)
  obtain ⟨a, ha⟩ := (Symmetry.orbit_iff (normalBounded hs rank)).mp h
  exact ⟨a, ha.symm⟩

theorem minimal {s t : State} (hs : Bounded s) (h : Related s t)
    (rank : State → Nat) : rank (normal rank s) ≤ rank t := by
  obtain ⟨a, ha⟩ := (Symmetry.orbit_iff hs).mp h
  rw [← ha]
  exact List.apply_minOn_le_of_mem (f := fun b : Symmetry.Index => rank (Symmetry.act b s)) (mem_indices a)

/-- An injective rank gives a unique representative for every orbit,
including orbits with nontrivial stabilizers. -/
theorem invariant {s t : State} (hs : Bounded s) (h : Related s t)
    (rank : State → Nat)
    (injective : ∀ x y, Bounded x → Bounded y → rank x = rank y → x = y) :
    normal rank s = normal rank t := by
  have ht := relatedBounded hs h
  apply injective _ _ (normalBounded hs rank) (normalBounded ht rank)
  apply Nat.le_antisymm
  · exact minimal hs (Fto.Lower.connect h (normalRelated ht rank)) rank
  · exact minimal ht (Fto.Lower.connect (Fto.Lower.symm hs h)
      (normalRelated hs rank)) rank

/-- Canonical states are constant on concrete symmetry orbits. -/
theorem canonicalInvariant {s t : State} (hs : Bounded s) (h : Related s t) :
    normal rank s = normal rank t :=
  invariant hs h rank rankInjective

theorem canonicalIdempotent {s : State} (hs : Bounded s) :
    normal rank (normal rank s) = normal rank s :=
  (canonicalInvariant hs (normalRelated hs rank)).symm

theorem sameOrbit {s t : State} (hs : Bounded s) (ht : Bounded t) :
    normal rank s = normal rank t ↔ Related s t := by
  constructor
  · intro he
    have h := normalRelated ht rank
    rw [← he] at h
    exact Fto.Lower.connect (normalRelated hs rank) (Fto.Lower.symm ht h)
  · exact canonicalInvariant hs

/-- Canonicalization preserves the physical turn budget in both directions. -/
theorem withinNormal {s : State} (hs : Bounded s) (n : Nat) :
    within (normal rank s) n ↔ within s n := by
  constructor
  · intro h
    obtain ⟨a, ha⟩ := transport hs rank
    rw [ha]
    exact Symmetry.expand (normalBounded hs rank) h a
  · intro h
    exact Symmetry.expand hs h (best rank s)

end Fto.Lower.PhysicalNormalizer

#print axioms Fto.Lower.PhysicalNormalizer.rankInjective
#print axioms Fto.Lower.PhysicalNormalizer.sameOrbit
#print axioms Fto.Lower.PhysicalNormalizer.withinNormal
