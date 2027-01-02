import SplitProduct
import ResidualMasks

/-! Factor-key certificates for a bank of physical routes. A bit denotes
    one ordered, costed route, not merely a projected endpoint. A shared
    set bit supplies the same route for both projections. -/
namespace Fto.Construct23.MaskedProduct
open Fto Fto.Construct23.SplitProduct Fto.Construct23.ArrivalUnion

theorem common_bit {a b : Nat} (h : a &&& b ≠ 0) :
    ∃ q, a.testBit q = true ∧ b.testBit q = true := by
  have hb := Nat.testBit_log2 h
  rw [Nat.testBit_and, Bool.and_eq_true] at hb
  exact ⟨(a &&& b).log2, hb⟩

/-- Keys can describe the two halves of a checkerboard orbit. Soundness is
    required for every advertised bit. It can be proved with separate
    projected transition tables using SplitProduct.project_run. -/
structure Bank (L R : Type) where
  p : Site → Bool
  start : Nat → State
  word : Nat → List Move
  startGoal : ∀ q, goal (start q)
  cost : ∀ q, (word q).length ≤ 23
  leftCode : L → State
  rightCode : R → State
  leftMask : L → Nat
  rightMask : R → Nat
  leftSound : ∀ l q, (leftMask l).testBit q = true →
    project p (run (start q) (word q)) = leftCode l
  rightSound : ∀ r q, (rightMask r).testBit q = true →
    project (fun i => !(p i)) (run (start q) (word q)) = rightCode r

/-- A checkerboard-specific bank can certify the two projected tail
    computations independently. The same route ID prices the head and tail
    together, including their actual order. -/
structure SplitBank (L R : Type) where
  p : Site → Bool
  start : Nat → State
  headWord : Nat → List Move
  tailWord : Nat → List Move
  startGoal : ∀ q, goal (start q)
  cost : ∀ q, (headWord q).length + (tailWord q).length ≤ 23
  stableTail : ∀ q m, m ∈ tailWord q → stable p m
  leftCode : L → State
  rightCode : R → State
  leftMask : L → Nat
  rightMask : R → Nat
  leftSound : ∀ l q, (leftMask l).testBit q = true →
    run (project p (run (start q) (headWord q))) (tailWord q) = leftCode l
  rightSound : ∀ r q, (rightMask r).testBit q = true →
    run (project (fun i => !(p i)) (run (start q) (headWord q))) (tailWord q) = rightCode r

def SplitBank.toBank {L R : Type} (b : SplitBank L R) : Bank L R where
  p := b.p
  start := b.start
  word := fun q => b.headWord q ++ b.tailWord q
  startGoal := b.startGoal
  cost := by intro q; simpa only [List.length_append] using b.cost q
  leftCode := b.leftCode
  rightCode := b.rightCode
  leftMask := b.leftMask
  rightMask := b.rightMask
  leftSound := by
    intro l q h
    rw [run_append, project_run _ _ (b.stableTail q)]
    exact b.leftSound l q h
  rightSound := by
    intro r q h
    rw [run_append, project_run _ _ (fun m hm => stable_other (b.stableTail q m hm))]
    exact b.rightSound r q h

theorem Bank.cover {L R : Type} (b : Bank L R) {s : State} (l : L) (r : R)
    (hl : project b.p s = b.leftCode l)
    (hr : project (fun i => !(b.p i)) s = b.rightCode r)
    (hit : b.leftMask l &&& b.rightMask r ≠ 0) : within s 23 := by
  obtain ⟨q,hq,hq'⟩ := common_bit hit
  have eq : run (b.start q) (b.word q) = s := by
    apply project_ext b.p
    · exact (b.leftSound l q hq).trans hl.symm
    · exact (b.rightSound r q hq').trans hr.symm
  refine ⟨back (b.word q), by simpa only [back_length] using b.cost q, ?_⟩
  rw [← eq, undo]
  exact b.startGoal q

theorem Bank.region {L R : Type} (b : Bank L R) (region : State → Prop)
    (lk : State → L) (rk : State → R)
    (hl : ∀ s, region s → project b.p s = b.leftCode (lk s))
    (hr : ∀ s, region s → project (fun i => !(b.p i)) s = b.rightCode (rk s))
    (hit : ∀ s, region s → b.leftMask (lk s) &&& b.rightMask (rk s) ≠ 0) :
    ∀ s, region s → within s 23 :=
  fun s hs => b.cover (lk s) (rk s) (hl s hs) (hr s hs) (hit s hs)

/-- A small two-route control with the actual Pi182 first prefix and two
    checkerboard endings. This is not the large Pi182 orbit certificate. -/
def sampleWord (q : Nat) : List Move := controlHead ++ [if q = 0 then 3 else 4]
def sampleCode (i : Fin 2) : State := run controlStart (sampleWord i.val)
def sampleMask (i : Fin 2) : Nat := 2^i.val

private theorem sample_bit {i : Fin 2} {q : Nat}
    (h : (sampleMask i).testBit q = true) : i.val = q := by
  simpa only [sampleMask, Nat.testBit_two_pow, decide_eq_true_eq] using h

def sampleBank : Bank (Fin 2) (Fin 2) where
  p := activeCore
  start := fun _ => controlStart
  word := sampleWord
  startGoal := fun _ => ⟨6, rfl⟩
  cost := by intro q; simp [sampleWord, controlHead]
  leftCode := fun i => project activeCore (sampleCode i)
  rightCode := fun i => project (fun j => !(activeCore j)) (sampleCode i)
  leftMask := sampleMask
  rightMask := sampleMask
  leftSound := by
    intro i q h
    have e := sample_bit h
    subst q
    rfl
  rightSound := by
    intro i q h
    have e := sample_bit h
    subst q
    rfl

theorem sample_replay : within (sampleCode 0) 23 :=
  sampleBank.cover (0 : Fin 2) (0 : Fin 2) rfl rfl (by decide)

-- Different routes on each side do not certify a common physical route.
theorem disjoint_control : sampleMask (0 : Fin 2) &&& sampleMask (1 : Fin 2) = 0 := by
  decide

#print axioms SplitBank.toBank
#print axioms common_bit
#print axioms Bank.cover
#print axioms Bank.region
#print axioms sample_replay
end Fto.Construct23.MaskedProduct
