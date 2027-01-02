import PartitionBlock

/-! One member of the supplied mini4few library, proved for every matching
    endpoint. The guard is sufficient even when more colours coincide. -/
namespace Fto.Construct23.PartitionRuleExample
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 1000000000

def u : List Move := [11,13,15,5]
def v : List Move := [14,11,13,15,5]
def d : List Shift := [3,2,7,6,7]
def rep (i : Site) : Site := if i.val = 38 then 36 else if i.val = 52 then 44 else i

theorem d_moves : d.map bmove = ([6,7,14,15,14] : List Move) := by decide +kernel

theorem bridge (x : State) (h₁ : x 38 = x 36) (h₂ : x 52 = x 44) :
    run (run x u) (d.map bmove) = run x v := by
  have agree : ∀ i, x i = x (rep i) := by
    intro i
    by_cases h : i.val = 38
    · have hi : i = 38 := Fin.ext h
      subst i
      exact h₁
    · by_cases h' : i.val = 52
      · have hi : i = 52 := Fin.ext h'
        subst i
        exact h₂
      · simp [rep,h,h']
  have check : run (PartitionTransport.marked rep) (u ++ d.map bmove) =
      run (PartitionTransport.marked rep) v := by
    rw [d_moves]
    funext i
    have h : ∀ j : Site, run (PartitionTransport.marked rep) (u ++ [6,7,14,15,14]) j =
        run (PartitionTransport.marked rep) v j := by decide +kernel
    exact h i
  rw [← run_append]
  exact PartitionTransport.transport rep x agree _ _ check

def words : List (List Shift) := [
  [5,4,2,5,3,4,3,1,0],
  [4,1,3,2,5,3,2,1],
  [7,2,5,4,3,0,2,7,0],
  [1,3,1,4,1,7,2,1],
  [2,5,2,7,2,0,3,2],
  [7,0,1,4,6,3,5,0,1],
  [4,2,3,5,2,5,4,2],
  [1,7,5,0,5,7,5,0],
  [2,4,2,7,2,4,5,7],
  [6,7,4,7,5,4,2,0],
  [7,5,0,3,2,5,3,5],
  [2,7,1,2,4,7,1,6,1],
  [6,3,1,4,2,5,0,2,1],
  [6,1,0,7,0,6,0,7,1],
  [1,7,2,1,2,0,7,1],
  [5,0,5,6,7,1,7,1,0],
  [5,2,5,7,1,2,7,5],
  [6,5,0,1,7,4,7,5],
  [1,3,6,1,6,1,6,0,3],
  [1,4,6,7,1,6,1,6],
  [2,0,2,3,5,4,5,3,2],
  [3,1,4,2,1,4,3,6,4],
  [4,1,6,0,1,7,6,1],
  [5,3,1,2,1,3,0],
  [5,6,0,7,5,4,7,5,3],
  [7,4,1,7,1,7,4,1],
  [7,5,0,5,7,1,7,1,0],
  [4,3,6,1,4,3,2,4,3],
  [6,3,1,6,7,4,6,0,1],
  [7,0,1,7,1,2,7,4,1],
  [4,7,1,4,1,4,3,6,1],
  [6,7,5,0,5,3,1,0]
]
theorem size : words.length = 32 := by decide +kernel

theorem checks : ∀ i : Fin 32,
    let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
    let z := words[i.val]'(by rw [size]; exact i.isLt)
    z.length ≤ 9 ∧ (∀ j : Tip, cWord (d ++ z) j = Shell.perm p.1 j) ∧
      eWord (d ++ z) = p.2 := by decide +kernel

theorem repairs : ∀ p ∈ Shell.tails, ∃ z : List Shift, z.length ≤ 9 ∧
    cWord (d ++ z) = Shell.perm p.1 ∧ eWord (d ++ z) = p.2 := by
  intro p hp
  obtain ⟨i,hi,he⟩ := List.getElem_of_mem hp
  have hi' : i < 32 := by simpa only [Shell.tail_size] using hi
  have h := checks ⟨i,hi'⟩
  dsimp only at h
  rw [he] at h
  exact ⟨_,h.1,funext h.2.1,h.2.2⟩

theorem covered (r : Fin 12) (head : List Move) (hc : head.length ≤ 9)
    (h₁ : run (frame r) head 38 = run (frame r) head 36)
    (h₂ : run (frame r) head 52 = run (frame r) head 44)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (run (frame r) head) u) w) 23 := by
  apply PartitionBlock.covered r head u v d
  · change head.length + 4 + 10 ≤ 23
    omega
  · change head.length + 5 + 9 ≤ 23
    omega
  · exact bridge _ h₁ h₂
  · exact repairs
  · exact hw

#print axioms covered
end Fto.Construct23.PartitionRuleExample
