import Fto.BitRoute

namespace Fto.RankPlanes

/-- Bit i of each column is one digit of the rank of edge index i. -/
structure Plane where
  low : Nat
  two : Nat
  four : Nat
  eight : Nat

def value (a b c d : Bool) : Nat :=
  a.toNat + 2*b.toNat + 4*c.toNat + 8*d.toNat

def Plane.read (p : Plane) (i : Nat) :=
  value (p.low.testBit i) (p.two.testBit i) (p.four.testBit i) (p.eight.testBit i)

def Plane.route (w : List (Nat × Nat)) (p : Plane) : Plane :=
  ⟨BitRoute.route w p.low, BitRoute.route w p.two,
   BitRoute.route w p.four, BitRoute.route w p.eight⟩

theorem read_route {w : List (Nat × Nat)} {i j : Nat}
    (h : ∀ x : Nat, (BitRoute.route w x).testBit i = x.testBit j) (p : Plane) :
    (Plane.route w p).read i = p.read j := by
  simp only [Plane.read, Plane.route, h]

/-- Borrow from the next digit of x when subtracting y and a previous borrow. -/
def borrow (x y b : Nat) := (y ||| b) ^^^ (x &&& (y ^^^ b))

def below (p q : Plane) :=
  borrow p.eight q.eight (borrow p.four q.four
    (borrow p.two q.two (borrow p.low q.low 0)))

def high (p : Plane) := p.eight &&& (p.four ||| p.two)

private def bit (x y b : Bool) := (y || b) ^^ (x && (y ^^ b))

private theorem bit_borrow (x y b i : Nat) :
    (borrow x y b).testBit i = bit (x.testBit i) (y.testBit i) (b.testBit i) := by
  simp only [borrow,bit,Nat.testBit_xor,Nat.testBit_or,Nat.testBit_and]

private theorem comparison : ∀ a b c d e f g h : Bool,
    bit d h (bit c g (bit b f (bit a e false))) = decide (value a b c d < value e f g h) :=
  by decide +kernel

theorem below_iff (p q : Plane) (i : Nat) :
    (below p q).testBit i = true ↔ p.read i < q.read i := by
  simp only [below,Plane.read,bit_borrow,Nat.zero_testBit,comparison,decide_eq_true_eq]

theorem high_iff (p : Plane) (i : Nat) :
    (high p).testBit i = true ↔ 10 ≤ p.read i := by
  simp only [high,Plane.read,Nat.testBit_and,Nat.testBit_or]
  exact (by decide +kernel : ∀ a b c d : Bool,
    (d && (c || b)) = true ↔ 10 ≤ value a b c d) _ _ _ _

def hits (p : Plane) : List Plane → Nat
  | [] => 0
  | q :: qs => below q p ||| hits p qs

theorem hits_iff (p : Plane) (qs : List Plane) (i : Nat) :
    (hits p qs).testBit i = true ↔ ∃ q ∈ qs, q.read i < p.read i := by
  induction qs with
  | nil => simp [hits]
  | cons q qs ih => simp [hits,below_iff,ih]

def passed (n : Nat) (p : Plane) (skip : Nat) (qs : List Plane) : Bool :=
  let all := 2^n - 1
  ((high p ||| skip ||| hits p qs) &&& all) == all

theorem finds {n : Nat} {p : Plane} {skip : Nat} {qs : List Plane}
    (checked : passed n p skip qs = true)
    {i : Nat} (hi : i < n) (low : p.read i ≤ 9) (needed : skip.testBit i ≠ true) :
    ∃ q ∈ qs, q.read i < p.read i := by
  have h := congrArg (fun x : Nat => x.testBit i) (beq_iff_eq.mp checked)
  have h₁ : (high p).testBit i ≠ true := fun e => by
    have := (high_iff p i).mp e
    omega
  have h₂ : skip.testBit i = false := by simpa using needed
  have h₃ : (high p).testBit i = false := by simpa using h₁
  apply (hits_iff p qs i).mp
  simpa [hi,h₂,h₃] using h

end Fto.RankPlanes
