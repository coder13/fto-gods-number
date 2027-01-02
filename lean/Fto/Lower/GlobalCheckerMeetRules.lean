import Std

/-! One centre comparison can serve several families. A match restores
every caller, since its action on corners need not be shared. The native
program supplies the signatures, the edge incidences and the counts. -/
namespace Fto.Lower.GlobalCheckerMeetRules

variable {Site Digit Edge U V Caller Row : Type}

structure Signature (S D E : Type) where
  edge : E
  colours : S → D
  slots : S → S

/-- Later permutations are applied between the two stored arrays. -/
def probe (q : Signature Site Digit Edge) (tail : Site → Site) :=
  q.colours ∘ tail ∘ q.slots

variable (plan : Caller → Signature Site Digit Edge)
  (source : U → Edge) (act : U → Site → Site) (target : V → Site → Digit)
  (restore : Caller → U → V → Row)

def raw (x : Row) :=
  ∃ i u v, source u = (plan i).edge ∧ probe (plan i) (act u) = target v ∧
    restore i u v = x

def shared (reps : List Caller) (x : Row) :=
  ∃ j ∈ reps, ∃ u v, source u = (plan j).edge ∧ probe (plan j) (act u) = target v ∧
    ∃ i, plan i = plan j ∧ restore i u v = x

theorem exact (reps : List Caller) (cover : ∀ i, ∃ j ∈ reps, plan i = plan j) (x : Row) :
    shared plan source act target restore reps x ↔ raw plan source act target restore x := by
  constructor
  · rintro ⟨j, _, u, v, hu, hv, i, eq, hx⟩
    exact ⟨i, u, v, by rw [eq]; exact hu, by rw [eq]; exact hv, hx⟩
  · rintro ⟨i, u, v, hu, hv, hx⟩
    obtain ⟨j, hj, eq⟩ := cover i
    exact ⟨j, hj, u, v, by rw [← eq]; exact hu, by rw [← eq]; exact hv, i, eq, hx⟩

/-- The upper twelve bits select a bin. The stored entry carries the
remaining 36 bits of the mixed key and an independent 28-bit address. -/
def entry (k i : Nat) := (k % 68719476736) * 268435456 + i

theorem sameKey {k l i j : Nat} (hi : i < 268435456) (hj : j < 268435456) :
    k / 68719476736 = l / 68719476736 ∧
      entry k i / 268435456 = entry l j / 268435456 ↔ k = l := by
  unfold entry
  omega

theorem address {k i : Nat} (hi : i < 268435456) : entry k i % 268435456 = i := by
  unfold entry
  omega

/-- A body with more than one stabilizing action has at most 24
distinct images modulo frames. Each such body costs at least 24
of the total deficit from 48 images per body. -/
def small (sizes : List Nat) := (sizes.filter (· ≤ 24)).length

theorem deficit (sizes : List Nat) (bound : ∀ n ∈ sizes, n ≤ 48) :
    sizes.sum + 24 * small sizes ≤ 48 * sizes.length := by
  induction sizes with
  | nil => simp [small]
  | cons n l ih =>
    have hn := bound n (by simp)
    specialize ih (by intro m hm; exact bound m (by simp [hm]))
    unfold small at *
    by_cases h : n ≤ 24 <;> simp [h] <;> omega

theorem symmetryLimit (sizes : List Nat) (bound : ∀ n ∈ sizes, n ≤ 48)
    (families : sizes.length = 56800010473823856)
    (positions : sizes.sum * 11520 = 31408133379194880000000) :
    small sizes ≤ 1491647712 := by
  have := deficit sizes bound
  omega

/-- A selection is listed in the original order. The excess of each
capacity above a threshold can be charged at most once. -/
def excess (caps : List Nat) (t : Nat) := (caps.map (· - t)).sum

theorem threshold {selected caps : List Nat} (h : selected.Sublist caps) (t : Nat) :
    selected.sum ≤ t * selected.length + excess caps t := by
  unfold excess
  induction h with
  | slnil => simp
  | cons a _ ih => simp only [List.map_cons, List.sum_cons]; omega
  | cons_cons a _ ih =>
    simp only [List.map_cons, List.sum_cons, List.length_cons, Nat.mul_succ]
    omega

/-- The path capacities and the per-family charge are external inputs.
Each deficient family may supply as much as 150 × 48 × 11,520. -/
theorem unmetFamilies {selected caps : List Nat} (h : selected.Sublist caps)
    (m : Nat) (charge : 9215469630259200000 ≤ selected.sum + 82944000 * m)
    (e26 : excess caps 277697190389264928 ≤ 1376977018420367088)
    (e28 : excess caps 274357750500056640 ≤ 1467434058967462224) :
    (selected.length ≤ 26 → 7455218723 ≤ m) ∧
    (selected.length ≤ 28 → 795941326 ≤ m) := by
  have a := threshold h 277697190389264928
  have b := threshold h 274357750500056640
  constructor <;> intro hn <;> omega

end Fto.Lower.GlobalCheckerMeetRules
