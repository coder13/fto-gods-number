import Std

/-! Integer bounds for unions of overlapping certified blocks. -/
namespace Fto.Lower.CoverageMultiplicity

def pairs : Nat → Nat
  | 0 => 0
  | n+1 => pairs n + n

def occupied (n : Nat) := if n = 0 then 0 else 1

theorem twicePairs (n : Nat) : 2 * pairs n + n = n*n := by
  induction n with
  | zero => decide
  | succ n ih =>
    simp only [pairs, Nat.add_mul, Nat.mul_add,
      Nat.one_mul, Nat.mul_one] at *
    omega

theorem firstTwo (n : Nat) : n ≤ occupied n + pairs n := by
  cases n with
  | zero => decide
  | succ n =>
    cases n with
    | zero => decide
    | succ n =>
      simp only [occupied, pairs, Nat.succ_ne_zero, ↓reduceIte]
      omega

def mass (ns : List Nat) := ns.sum
def unionSize (ns : List Nat) := (ns.map occupied).sum
def pairMass (ns : List Nat) := (ns.map pairs).sum

-- Each point occurs in n blocks. Summed pair multiplicities give
-- a lower bound on the distinct points covered by at least one block.
theorem bonferroni (ns : List Nat) : mass ns ≤ unionSize ns + pairMass ns := by
  induction ns with
  | nil => decide
  | cons n ns ih =>
    have h := firstTwo n
    simp only [mass, unionSize, pairMass, List.sum_cons, List.map_cons] at *
    omega

theorem boundedMultiplicity (ns : List Nat) (k : Nat)
    (h : ∀ n ∈ ns, n ≤ k) : mass ns ≤ k * unionSize ns := by
  induction ns with
  | nil => simp [mass, unionSize]
  | cons n ns ih =>
    have hn := h n (by simp)
    have ht := ih (fun x hx => h x (by simp [hx]))
    have hb : n ≤ k * occupied n := by
      by_cases hz : n = 0
      · simp [hz, occupied]
      · simpa [occupied, hz] using hn
    simp only [mass, unionSize, List.sum_cons, List.map_cons] at *
    rw [Nat.mul_add]
    omega

-- Two internally disjoint block inventories can overlap only at points
-- present in both inventories. Each such point costs one in the sum.
def bit (b : Bool) : Nat := if b then 1 else 0
def both (b : Bool × Bool) : Nat := bit (b.1 && b.2)
def either (b : Bool × Bool) : Nat := bit (b.1 || b.2)
def leftMass (xs : List (Bool × Bool)) := (xs.map (fun p => bit p.1)).sum
def rightMass (xs : List (Bool × Bool)) := (xs.map (fun p => bit p.2)).sum

theorem twoInventories (xs : List (Bool × Bool)) :
    (xs.map either).sum + (xs.map both).sum = leftMass xs + rightMass xs := by
  induction xs with
  | nil => rfl
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    cases a <;> cases b <;>
      simp only [List.map_cons, List.sum_cons, leftMass, rightMass] at * <;>
      simp only [either, both, bit, Bool.false_or, Bool.true_or,
        Bool.false_and, Bool.true_and, Bool.and_false, Bool.and_true,
        Bool.or_false, ↓reduceIte] at * <;> omega

theorem unionLower (xs : List (Bool × Bool)) (overlap : Nat)
    (h : (xs.map both).sum ≤ overlap) :
    leftMass xs + rightMass xs ≤ (xs.map either).sum + overlap := by
  have := twoInventories xs
  omega

end Fto.Lower.CoverageMultiplicity
