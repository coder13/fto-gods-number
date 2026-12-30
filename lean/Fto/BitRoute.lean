import Init

namespace Fto.BitRoute

/-- Swap each bit selected by m with the bit d positions above it. -/
def stage (d m x : Nat) : Nat :=
  let t := (x ^^^ (x >>> d)) &&& m
  (x ^^^ t) ^^^ (t <<< d)

def route (w : List (Nat × Nat)) (x : Nat) : Nat :=
  w.foldl (fun y s => stage s.1 s.2 y) x

/-- No position is both a lower and an upper endpoint in the same stage. -/
def valid (w : List (Nat × Nat)) : Bool :=
  w.all fun s => (s.2 &&& (s.2 <<< s.1)) == 0

theorem stage_source {d m : Nat} (h : m &&& (m <<< d) = 0) (i : Nat) :
    ∃ j : Nat, ∀ x : Nat, (stage d m x).testBit i = x.testBit j := by
  have disj := congrArg (fun n : Nat => n.testBit i) h
  simp only [Nat.testBit_and, Nat.testBit_shiftLeft, Nat.zero_testBit] at disj
  by_cases hd : i ≥ d
  · have he : d + (i - d) = i := by omega
    cases hl : m.testBit i <;> cases hu : m.testBit (i - d)
    · exact ⟨i, fun x => by simp [stage, hl, hu]⟩
    · refine ⟨i - d, fun x => ?_⟩
      simp [stage, hl, hu, hd, he]
      cases x.testBit i <;> cases x.testBit (i - d) <;> rfl
    · exact ⟨d + i, fun x => by simp [stage, hl, hu]⟩
    · simp [hl, hu, hd] at disj
  · cases hl : m.testBit i
    · exact ⟨i, fun x => by simp [stage, hl, hd]⟩
    · exact ⟨d + i, fun x => by simp [stage, hl, hd]⟩

theorem source {w : List (Nat × Nat)} (hw : valid w = true) (i : Nat) :
    ∃ j : Nat, ∀ x : Nat, (route w x).testBit i = x.testBit j := by
  induction w with
  | nil => exact ⟨i, fun _ => rfl⟩
  | cons s w ih =>
    simp only [valid, List.all_cons, Bool.and_eq_true, beq_iff_eq] at hw
    obtain ⟨k, hk⟩ := ih hw.2
    obtain ⟨j, hj⟩ := stage_source hw.1 k
    exact ⟨j, fun x => (hk (stage s.1 s.2 x)).trans (hj x)⟩

theorem source_lt {w : List (Nat × Nat)} {N i : Nat} (hw : valid w = true)
    (hmask : route w (2^N - 1) = 2^N - 1) (hi : i < N) :
    ∃ j < N, ∀ x : Nat, (route w x).testBit i = x.testBit j := by
  obtain ⟨j, hj⟩ := source hw i
  refine ⟨j, ?_, hj⟩
  simpa [hmask, hi] using (hj (2^N - 1)).symm

end Fto.BitRoute
