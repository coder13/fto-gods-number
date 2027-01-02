import Fto.Lower.GlobalCheckerCross

/-! A costed fibre step for a fixed checkerboard middle. The finite
enumeration and cost histogram are separate computational obligations. -/
namespace Fto.Lower.CheckerCyclicFibre
open GlobalCheckerCross

section
variable {X : Type} (g : Group X)
local infixl:70 " ⬝ " => g.mul
local prefix:80 "~ " => g.inv

/-- Moving a witnessed conjugate through the middle preserves the product.
The step can be iterated for any order of the witness. -/
theorem slide {a b c k l : X} (bridge : k ⬝ b = b ⬝ l) :
    ((a ⬝ k) ⬝ b) ⬝ (~l ⬝ c) = (a ⬝ b) ⬝ c := by
  calc
    _ = a ⬝ (((k ⬝ b) ⬝ ~l) ⬝ c) := by simp only [g.assoc]
    _ = a ⬝ (b ⬝ c) := by rw [bridge, g.undo]
    _ = _ := (g.assoc _ _ _).symm

/-- Iterating the slide keeps the same fixed-middle product. -/
def advance (k l : X) (p : X × X) : X × X :=
  (p.1 ⬝ k, ~l ⬝ p.2)

def walk (k l : X) : Nat → X × X → X × X
  | 0, p => p
  | n+1, p => walk k l n (advance g k l p)

theorem walk_preserves {b k l : X} (bridge : k ⬝ b = b ⬝ l)
    (n : Nat) (p : X × X) :
    (((walk g k l n p).1 ⬝ b) ⬝ (walk g k l n p).2) =
      ((p.1 ⬝ b) ⬝ p.2) := by
  induction n generalizing p with
  | zero => rfl
  | succ n ih =>
    rw [walk, ih]
    exact slide g bridge

end
#print axioms slide
#print axioms walk_preserves
end Fto.Lower.CheckerCyclicFibre
