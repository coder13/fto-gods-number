import OrderedFingerprint
import EndpointFingerprintData
import SingleBodyProbe

/-! Separation of the 29 transported physical endpoints. The sorted table
    carries an inverse key for each fingerprint. -/
namespace Fto.Construct23.EndpointFingerprint
open Fto Fto.Fibre Fto.Construct23.ExtendedCorner
open Fto.Construct23.SingleBodyProbe Fto.Construct23.OrderedFingerprint
open Fto.Construct23.EndpointFingerprintData

set_option maxRecDepth 100000
set_option maxHeartbeats 0

abbrev Key := Fin 29 × Symmetry.Index
abbrev Slot := Fin 29 × Fin 576

def number (k : Key) : Nat := 576*k.1.val + 48*k.2.1.val + k.2.2.val

def rank (k : Key) : Slot :=
  let n := (ranks.getD ((number k)/576) #[]).getD ((number k)%576) 0
  (Fin.ofNat 29 (n/576), Fin.ofNat 576 (n%576))

def entry (q : Slot) : Nat × Nat :=
  ((entries.getD q.1.val #[]).toList).getD q.2.val (0,0)

def vals (i : Fin 29) : List Nat :=
  ((entries.getD i.val #[]).toList).map Prod.fst

theorem vals_length : ∀ i, (vals i).length = 576 := by decide +kernel

theorem val_link (i : Fin 29) (c : Fin 576) :
    (vals i)[c.val]'(by rw [vals_length]; exact c.isLt) = (entry (i,c)).1 := by
  unfold vals entry
  rw [List.getElem_map, List.getElem_eq_getD]

theorem local_inc : ∀ i, increasing (vals i) = true := by decide +kernel

private theorem pairwise_lt (xs : List Nat) (h : increasing xs = true) :
    xs.Pairwise (· < ·) := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    apply List.pairwise_cons.mpr
    refine ⟨above a xs h, ih ?_⟩
    cases xs with
    | nil => rfl
    | cons b xs =>
      have hh : a < b ∧ increasing (b :: xs) = true := by
        simpa [increasing, Bool.and_eq_true] using h
      exact hh.2

theorem local_lt (i : Fin 29) (a b : Fin 576) (h : a.val < b.val) :
    (entry (i,a)).1 < (entry (i,b)).1 := by
  have hh := (List.pairwise_iff_getElem.mp (pairwise_lt _ (local_inc i)))
    a.val b.val (by rw [vals_length]; exact a.isLt)
    (by rw [vals_length]; exact b.isLt) h
  simpa only [val_link] using hh

theorem boundary : ∀ i j : Fin 29, i.val < j.val →
    (entry (i,575)).1 < (entry (j,0)).1 := by decide +kernel

private theorem local_le (i : Fin 29) (a b : Fin 576) (h : a.val ≤ b.val) :
    (entry (i,a)).1 ≤ (entry (i,b)).1 := by
  rcases Nat.eq_or_lt_of_le h with e | e
  · have : a = b := Fin.ext e
    subst b
    exact Nat.le_refl _
  · exact Nat.le_of_lt (local_lt i a b e)

theorem slot_injective (a b : Slot) (h : (entry a).1 = (entry b).1) :
    a = b := by
  rcases a with ⟨i,c⟩
  rcases b with ⟨j,d⟩
  have hij : i = j := by
    apply Fin.ext
    rcases Nat.lt_trichotomy i.val j.val with hlt | he | hgt
    · have x := local_le i c 575 (by have := c.isLt; omega)
      have y := local_le j 0 d (by omega)
      have z := boundary i j hlt
      omega
    · exact he
    · have x := local_le j d 575 (by have := d.isLt; omega)
      have y := local_le i 0 c (by omega)
      have z := boundary j i hgt
      omega
  subst j
  have hcd : c = d := by
    apply Fin.ext
    rcases Nat.lt_trichotomy c.val d.val with hlt | he | hgt
    · have := local_lt i c d hlt
      omega
    · exact he
    · have := local_lt i d c hgt
      omega
  exact Prod.ext rfl hcd

-- The rank-to-key round trip is checked for all keys.
theorem number_injective : Function.Injective number := by
  rintro ⟨i,r,c⟩ ⟨j,s,d⟩ h
  change 576*i.val+48*r.val+c.val = 576*j.val+48*s.val+d.val at h
  have := i.isLt
  have := j.isLt
  have := r.isLt
  have := s.isLt
  have := c.isLt
  have := d.isLt
  have hi : i = j := Fin.ext (by omega)
  have hr : r = s := Fin.ext (by omega)
  have hc : c = d := Fin.ext (by omega)
  subst j
  subst s
  subst d
  rfl

theorem key_injective_of_roundtrip
    (roundtrip : ∀ k : Key, (entry (rank k)).2 = number k)
    {a b : Key} (h : (entry (rank a)).1 = (entry (rank b)).1) : a = b := by
  have e := slot_injective _ _ h
  apply number_injective
  exact (roundtrip a).symm.trans ((congrArg (fun q => (entry q).2) e).trans (roundtrip b))

#print axioms slot_injective
#print axioms key_injective_of_roundtrip
end Fto.Construct23.EndpointFingerprint
