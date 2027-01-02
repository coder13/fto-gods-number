import Std

/-! Capacity of the fixed thirteen-turn, two-entry certificate scheme.
The orbit and distinct-root hypotheses are geometric inputs. The list
argument below formalizes the incidence count once those are supplied. -/
namespace Fto.Lower.GlobalCheckerFixed13

/-- Two distinct side-labelled root incidences per certified orbit. -/
theorem pairedBound (p : Nat) (orbits : List (Nat × Nat))
    (distinct : (orbits.flatMap fun x => [x.1, x.2]).Nodup)
    (bounded : ∀ i ∈ orbits.flatMap (fun x => [x.1, x.2]), i < 2*p) :
    orbits.length ≤ p := by
  have sub : (orbits.flatMap fun x => [x.1, x.2]) ⊆ List.range (2*p) := by
    intro i hi
    exact List.mem_range.mpr (bounded i hi)
  have h := distinct.length_le_of_subset sub
  have len' : ∀ xs : List (Nat × Nat),
      (xs.flatMap fun x => [x.1, x.2]).length = xs.length + xs.length := by
    intro xs
    induction xs with
    | nil => rfl
    | cons x xs ih =>
      simp only [List.flatMap_cons, List.length_append, List.length_cons,
        List.length_nil, ih]
      omega
  have len := len' orbits
  rw [len, List.length_range] at h
  omega

/-- Counts at depths n+1 and n+2 and the cumulative count through n+2. -/
def counts : Nat → Nat × Nat × Nat
  | 0 => (16, 208, 225)
  | n+1 =>
    let (a,b,s) := counts n
    (b, 12*(a+b), s+12*(a+b))

theorem prefixes : (counts 11).2.2 = 380001797278497 := by decide +kernel

def fac : Nat → Nat
  | 0 => 1
  | n+1 => (n+1) * fac n

theorem population :
    (fac 12 / 2 / 12) * (fac 12 / (fac 3)^4)^2 * 11520 =
      31408133379194880000000 := by decide +kernel

theorem cap (k : Nat) (h : k ≤ (counts 11).2.2) :
    k * 933120 ≤ 354587277076511120640 := by
  rw [prefixes] at h
  omega

end Fto.Lower.GlobalCheckerFixed13
