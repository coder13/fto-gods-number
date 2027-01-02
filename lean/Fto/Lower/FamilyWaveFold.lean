import Fto.Lower.FamilyWaveOffsets

/-! The replacement reaches a different entry in the same checkerboard
block. Its distance is measured before applying the relative shift.
A new finish may be chosen separately for each target. -/
namespace Fto.Lower.FamilyWaveFold
open Sliced FamilyWaveOffsets
open FamilyWaveDual

def identical (b : Book) : Bool :=
  decide (∀ p : Site, output b p.val = initialRows b.n p.val)

/-- Unconditional substitution. The right side includes the B shift,
so this equality concerns the endpoint, not the length charged to entry. -/
theorem replace (b : Book) (ok : identical b = true) (i : Fin b.n) (s : State) :
    run s (rule b i.val).shortcut = run s (rule b i.val).original := by
  have same : run s (difference (rule b i.val)) = s := by
    funext p
    rw [run_source]
    apply congrArg s
    apply Fin.ext
    rw [symbols b i p]
    unfold lane
    unfold identical at ok
    rw [of_decide_eq_true ok p]
    exact byte_repeat i.isLt (by omega)
  rw [difference,run_append] at same
  exact ((run_eq _ _ _).mp same).trans (by rw [undo_undo])

def shifted (b : Batch) (path : List Nat) : Batch :=
  { b with start := path.foldl (turn b.count) b.start }

/-- Recover the shorter entry from the original position by playing
the inverse of the reported shift. -/
theorem certified (b : Batch) (path : List Nat)
    (h : good (shifted b path) = true) (i : Fin b.count) :
    within (run (lane b.start i.val) (decode i.val path)) b.words.length := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  rw [eval i.isLt]
  exact replayBound (shifted b path) h.2 i

theorem finish (s : State) (n : Nat) (shift route target : List Move)
    (early : within (run s (undo shift)) n)
    (same : run (run s (undo shift)) route = run s target)
    (budget : route.length + n ≤ 23) : within (run s target) 23 := by
  rw [← same]
  apply prepend (u := undo route) (n := n)
  · rwa [run_undo]
  · rwa [undo_length]

/-- Combine the original ball with the entries chosen for its exceptions. -/
theorem cover {I : Type} (s : State) (n : Nat) (w : I → List Move)
    (base : within s n)
    (gaps : ∀ i, 23 < (w i).length + n →
      ∃ (k : Nat) (shift route : List Move),
        within (run s (undo shift)) k ∧
        run (run s (undo shift)) route = run s (w i) ∧
        route.length + k ≤ 23) : ∀ i, within (run s (w i)) 23 := by
  intro i
  by_cases h : 23 < (w i).length + n
  · obtain ⟨k,shift,route,early,equal,budget⟩ := gaps i h
    exact finish s k shift route (w i) early equal budget
  · apply prepend (u := undo (w i)) (n := n)
    · rwa [run_undo]
    · rw [undo_length]
      omega

end Fto.Lower.FamilyWaveFold
