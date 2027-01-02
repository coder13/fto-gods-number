import Std

namespace Fto.Lower.ReplayTables

variable {K X : Type}

/-- Apply the forward tables in the listed order. -/
def walk (f : K → X → X) : List K → X → X
  | [], x => x
  | k :: ks, x => walk f ks (f k x)

/-- Apply the corresponding reverse tables in the opposite order. -/
def back (r : K → X → X) : List K → X → X
  | [], y => y
  | k :: ks, y => r k (back r ks y)

/-- Checking each table pair once suffices for every sequence of table keys. -/
theorem roundTrip (f r : K → X → X) (h : ∀ k x, r k (f k x) = x)
    (ks : List K) (x : X) : back r ks (walk f ks x) = x := by
  induction ks generalizing x with
  | nil => rfl
  | cons k ks ih =>
    change r k (back r ks (walk f ks (f k x))) = x
    rw [ih, h]

#print axioms roundTrip

end Fto.Lower.ReplayTables
