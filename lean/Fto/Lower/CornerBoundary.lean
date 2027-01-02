import Fto.Lower.SharedCases
import Fto.Lower.CornerCriterion
import Fto.Examples.Extend23

/-! Changing either end of a path to aligned corners breaks alignment.
Only the corner coordinates are compared, never the interchangeable centres. -/
namespace Fto.Lower.CornerBoundary
open Orbit CornerCriterion
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

theorem given : aligned (run solved (Examples.Extend23.parent false)) := by
  refine ⟨2,funext ?_⟩
  change ∀ i, corners (run solved (Examples.Extend23.parent false)) i = corners (frame 2) i
  decide +kernel

-- Lookup on three corner colours. Both sides of the table are checked below.
private def sample (x : State) := (x 0,x 4,x 21)

private def mask (x : Nat × Nat × Nat) : Nat :=
  (0x400000220000000010000200004000000000000000000000000000104020000020000000120000000000000000000000000000000000000000000000000
    >>> (x.1 + 8 * x.2.1 + 64 * x.2.2)) % 2

private theorem separated (r t : Fin 12) (m : Move) :
    sample (SharedCases.translate (step solved m) (frame r)) ≠ sample (frame t) := by
  have miss : ∀ r m, mask (sample (SharedCases.translate (step solved m) (frame r))) = 0 := by
    decide +kernel
  have hit : ∀ t, mask (sample (frame t)) = 1 := by decide +kernel
  intro h
  have bad := congrArg mask h
  rw [miss,hit] at bad
  contradiction

private theorem truncate (x : State) : sample (corners x) = sample x := rfl

private theorem transfer (x t : State) :
    sample (SharedCases.translate t (corners x)) = sample (SharedCases.translate t x) := rfl

theorem prependBreaks {w : List Move} (h : aligned (run solved w)) (m : Move) :
    ¬aligned (run solved (m::w)) := by
  obtain ⟨r,e⟩ := h
  rintro ⟨t,a⟩
  have base : corners (SharedCases.translate (step solved m) solved) =
      corners (step solved m) := funext ((by decide +kernel :
        ∀ n i, corners (SharedCases.translate (step solved n) solved) i =
          corners (step solved n) i) m)
  apply separated r t m
  have q := congrArg (fun x => sample (SharedCases.translate (step solved m) x)) e
  change sample (SharedCases.translate _ (corners (run solved w))) =
      sample (SharedCases.translate _ (corners (frame r))) at q
  rw [transfer, transfer, SharedCases.path, ← truncate (run _ w), corners_run, base,
      ← corners_run] at q
  change corners (run (step solved m) w) = corners (frame t) at a
  rw [a, truncate] at q
  exact q.symm

theorem both {w : List Move} (h : aligned (run solved w)) (front : Bool) (m : Move) :
    ¬aligned (run solved (if front then m::w else w ++ [m])) := by
  cases front
  · change ¬aligned (run solved (w ++ [m]))
    rw [run_append]
    exact neighbor h m
  · exact prependBreaks h m

theorem givenBoth (front : Bool) (m : Move) :
    ¬aligned (run solved (Examples.Extend23.route false front m)) :=
  both (w := Examples.Extend23.parent false) given front m

/-- A candidate with aligned corners at exact distance 24 must have
a predecessor at exact distance 23, one turn from alignment. -/
theorem alignedParent {s : State} (hs : legal s) (a : aligned s)
    (yes : within s 24) (no : ¬within s 23) :
    ∃ m, Extend23.Boundary (step s m) ∧ ¬aligned (step s m) ∧
      step (step s m) (inverse m) = s := by
  obtain ⟨w,le,g⟩ := yes
  cases w with
  | nil => exact (no ⟨[],by decide,g⟩).elim
  | cons m w =>
    refine ⟨m,⟨Extend23.legalStep hs m,⟨w,?_,g⟩,?_⟩,neighbor a m,undo_step s m⟩
    · simp only [List.length_cons] at le
      omega
    · intro short
      exact no (prepend (u := [m]) (n := 22) short (by simp))

#print axioms alignedParent
#print axioms givenBoth
end Fto.Lower.CornerBoundary
