import Fto.Lower.PhysicalOrbit
import Fto.Lower.TargetPartition
import Fto.Lower.TargetSlack

/-! Concrete physical normalization using the certified symmetry tables. -/
namespace Fto.Lower.PhysicalNormalization
open Fto

abbrev Bounded := {s : State // ∀ i, s i < 60}

/-- Base-60 encoding, with the least significant site first. -/
def encode : (n : Nat) → (Fin n → Nat) → Nat
  | 0, _ => 0
  | n+1, f => f 0 + 60 * encode n (fun i => f i.succ)

theorem encode_injective (n : Nat) (f g : Fin n → Nat)
    (hf : ∀ i, f i < 60) (hg : ∀ i, g i < 60)
    (h : encode n f = encode n g) : f = g := by
  induction n with
  | zero => exact funext (fun i => Fin.elim0 i)
  | succ n ih =>
    have he : f 0 + 60 * encode n (fun i => f i.succ) =
        g 0 + 60 * encode n (fun i => g i.succ) := h
    have hf0 := hf 0
    have hg0 := hg 0
    have h0 : f 0 = g 0 := by omega
    have ht : encode n (fun i => f i.succ) = encode n (fun i => g i.succ) := by omega
    have hs := ih (fun i => f i.succ) (fun i => g i.succ)
      (fun i => hf _) (fun i => hg _) ht
    funext i
    exact Fin.cases h0 (fun j => congrFun hs j) i

/-- A change at the most significant differing digit decides the rank. -/
theorem encode_lt_high (n : Nat) (f g : Fin n → Nat)
    (hf : ∀ i, f i < 60) (hg : ∀ i, g i < 60) (j : Fin n)
    (hj : f j < g j) (hh : ∀ i, j.val < i.val → f i = g i) :
    encode n f < encode n g := by
  induction n with
  | zero => exact Fin.elim0 j
  | succ n ih =>
    revert hj hh
    refine Fin.cases ?_ (fun k => ?_) j
    · intro hj hh
      have ht : (fun i : Fin n => f i.succ) = (fun i : Fin n => g i.succ) := by
        funext i
        exact hh _ (by change 0 < i.val + 1; omega)
      change f 0 + 60 * encode n _ < g 0 + 60 * encode n _
      rw [ht]
      omega
    · intro hj hh
      have ht := ih (fun i => f i.succ) (fun i => g i.succ)
        (fun i => hf _) (fun i => hg _) k hj
        (fun i hi => hh i.succ (by change k.val + 1 < i.val + 1; omega))
      have h0 := hf 0
      have h1 := hg 0
      change f 0 + 60 * encode n _ < g 0 + 60 * encode n _
      omega

/-- Reverse the native body-first comparison order so the most
significant digit is edge site 24. The permutation is its own inverse. -/
def order (i : Site) : Site := ⟨(83 - i.val) % 60, Nat.mod_lt _ (by decide)⟩

theorem order_involutive (i : Site) : order (order i) = i := by
  apply Fin.ext
  have := i.isLt
  change (83 - (83 - i.val) % 60) % 60 = i.val
  omega

def rank (x : Bounded) : Nat := encode 60 (fun i => x.val (order i))

def reverseSite (i : Site) : Site := ⟨59 - i.val, by have := i.isLt; omega⟩
def prioritySite (i : Site) : Site := ⟨(i.val + 24) % 60, Nat.mod_lt _ (by decide)⟩

theorem order_eq_priority (i : Site) : order i = prioritySite (reverseSite i) := by
  apply Fin.ext
  have := i.isLt
  change (83 - i.val) % 60 = ((59 - i.val) + 24) % 60
  omega

theorem reverse_twice (i : Site) : reverseSite (reverseSite i) = i := by
  apply Fin.ext
  have := i.isLt
  change 59 - (59 - i.val) = i.val
  omega

/-- Numerical rank compares physical sites in edge, centre, corner order,
with the first differing site deciding the comparison. -/
theorem rank_lt_first (x y : Bounded) (j : Site)
    (hj : x.val (prioritySite j) < y.val (prioritySite j))
    (hh : ∀ i : Site, i.val < j.val → x.val (prioritySite i) = y.val (prioritySite i)) :
    rank x < rank y := by
  apply encode_lt_high 60 _ _ (fun i => x.property _) (fun i => y.property _)
    (reverseSite j)
  · simpa only [order_eq_priority, reverse_twice] using hj
  · intro i hi
    rw [order_eq_priority]
    apply hh
    have hj' := j.isLt
    have hi' := i.isLt
    change 59 - j.val < i.val at hi
    change 59 - i.val < j.val
    omega

theorem rank_injective : Function.Injective rank := by
  intro x y h
  apply Subtype.ext
  have he := encode_injective 60 _ _ (fun i => x.property (order i))
    (fun i => y.property (order i)) h
  funext i
  have hi := congrFun he (order i)
  simpa only [order_involutive] using hi

def Related (x y : Bounded) : Prop := ∃ a, Symmetry.act a x.val = y.val

theorem refl (x : Bounded) : Related x x :=
  (Symmetry.orbit_iff x.property).mp (.start rfl)

theorem symm {x y : Bounded} (h : Related x y) : Related y x :=
  PhysicalOrbit.symmetry x.property h

theorem trans {x y z : Bounded} (h : Related x y) (j : Related y z) : Related x z :=
  PhysicalOrbit.transitivity x.property h j

noncomputable def normal := TargetPartition.normal Related rank refl

theorem normal_related (x : Bounded) : Related x (normal x) :=
  TargetPartition.related Related rank refl x

theorem normal_same {x y : Bounded} (h : Related x y) : normal x = normal y :=
  TargetPartition.same Related rank refl @symm @trans rank_injective h

theorem normal_idem (x : Bounded) : normal (normal x) = normal x :=
  (normal_same (normal_related x)).symm

def image (a : Symmetry.Index) (x : Bounded) : Bounded :=
  ⟨Symmetry.act a x.val, PhysicalOrbit.bounded x.property (Symmetry.generated x.property a)⟩

theorem related_image (a : Symmetry.Index) (x : Bounded) : Related x (image a x) :=
  ⟨a, rfl⟩

/-- This is the finite predicate used by a native canonical filter.
It agrees with the abstract normalizer, including stabilizer ties. -/
theorem normal_fixed_iff (x : Bounded) :
    normal x = x ↔ ∀ a : Symmetry.Index, rank x ≤ rank (image a x) := by
  constructor
  · intro hx a
    have h := TargetPartition.minimal Related rank refl x (image a x) (related_image a x)
    change rank (normal x) ≤ _ at h
    rwa [hx] at h
  · intro hx
    apply rank_injective
    apply Nat.le_antisymm
    · exact TargetPartition.minimal Related rank refl x x (refl x)
    · obtain ⟨a, ha⟩ := normal_related x
      have he : image a x = normal x := Subtype.ext ha
      exact he ▸ hx a

/-- Solving a representative transfers along the physical symmetry. -/
theorem transfer {x y : Bounded} {n : Nat} (h : Related x y)
    (hy : within y.val n) : within x.val n := by
  obtain ⟨a, ha⟩ := symm h
  rw [← ha]
  exact Symmetry.expand y.property hy a

/-- The normalized target must be in the orbit of a legal state.
This condition avoids assuming the selected representative is legal in
the fixed frame. -/
def Eligible (x : Bounded) : Prop := ∃ y : Bounded, legal y.val ∧ Related y x

theorem upper_of_normalized
    (checked : ∀ x : Bounded, Eligible x → normal x = x → within x.val 23) :
    upper 23 := by
  intro s hs
  let x : Bounded := ⟨s, Symmetry.legal_labels hs⟩
  have hx : Eligible (normal x) := ⟨x, hs, normal_related x⟩
  exact transfer (normal_related x) (checked _ hx (normal_idem x))

#print axioms rank_injective
#print axioms upper_of_normalized
end Fto.Lower.PhysicalNormalization
#print axioms Fto.Lower.PhysicalNormalization.normal_fixed_iff
#print axioms Fto.Lower.PhysicalNormalization.rank_lt_first
