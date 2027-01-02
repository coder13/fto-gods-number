/-! Arithmetic bound for adding arbitrary moves at boundaries of the
edge–middle–corner restricted language. The histograms and their completeness
are external premises of the interpretation, not established by this file. -/
namespace Fto.BoundaryCapacity

def count (budget : Nat) (a b c : List (Nat × Nat)) : Nat :=
  (a.map fun x => (b.map fun y => (c.map fun z =>
    if x.1 + y.1 + z.1 ≤ budget then x.2 * y.2 * z.2 else 0).sum).sum).sum

def edge : List (Nat × Nat) := [(0,1),(1,16),(2,160),(3,1408),(4,11712),(5,90912),(6,644756),(7,4070826),(8,21433009),(9,76410122),(10,109897795),(11,26611502),(12,328215),(13,366)]
def middle : List (Nat × Nat) := [(0,1),(2,16),(4,688),(5,960),(6,29184),(7,97344),(8,1408512),(9,6029568),(10,51834048),(11,242042880),(12,1724819904),(13,8652365568),(14,52356995664),(15,240010136736),(16,951756161616)]
def extra : List (Nat × Nat) := [(0,1),(10,4716),(11,6352),(12,84968),(13,69504),(14,824446),(15,713246),(16,7919942)]
def corner : List (Nat × Nat) := [(0,1),(9,16),(18,208)]
def base (budget : Nat) := count budget edge middle corner + count budget edge extra corner

theorem zero : base 23 = 18587459104305564142 := by decide +kernel
theorem one : base 22 = 4571241028453683904 := by decide +kernel
theorem two : base 21 = 1001192588306485858 := by decide +kernel

-- At most one inserted turn, in one of four boundaries, with 16 choices.
theorem atMostOne : base 23 + 4 * 16 * base 22 = 311146884925341333998 := by
  rw [zero, one]

theorem fractionBound :
    100000 * (base 23 + 4 * 16 * base 22) ≤ 47552 * 654336112126691174304 := by
  rw [atMostOne]
  decide

-- Two inserted turns can be distributed among four boundaries in ten ways.
-- The resulting counting bound already exceeds the number of classes, so
-- it gives no nontrivial obstruction or coverage guarantee.
theorem twoTurnBoundVacuous :
    654336112126691174304 <
      base 23 + 4 * 16 * base 22 + 10 * 16 * 16 * base 21 := by
  rw [zero, one, two]
  decide

-- If the two-turn full-site action has at most 225 distinct permutations,
-- the four same-boundary placements need at most 4 × 225 actions.
-- The six distinct-boundary placements have at most 16 × 16 each.
theorem refinedTwoTurnBoundVacuous :
    654336112126691174304 <
      base 23 + 4 * 16 * base 22 + (4 * 225 + 6 * 16 * 16) * base 21 := by
  rw [zero, one, two]
  decide

-- If only two fixed boundaries permit insertions, at most one turn
-- at each, the choices have a nontrivial global capacity ceiling.
theorem twoFixedBound :
    100000 * (base 23 + 2 * 16 * base 22 + 16 * 16 * base 21) ≤
      64370 * 654336112126691174304 := by
  rw [zero, one, two]
  decide

#print axioms fractionBound
end Fto.BoundaryCapacity
