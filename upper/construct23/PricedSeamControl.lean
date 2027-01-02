import PricedSeamForest

/-! A physical A–B seam followed by the complete priced B tail.
    Only this one seam is counted. -/
namespace Fto.Construct23.PricedSeamControl
open Fto Fto.Algebra Fto.Construct23.BOrbitForest
open Fto.Construct23.ChargedSegments Fto.Construct23.PricedSeamForest
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def a : Segment where
  sideB := false
  word := [0]
  corner := 1
  edge := eWord [0]
  price := 1
  small := by decide
  hit := by decide +kernel
  corners := by funext i; exact (by decide +kernel :
    ∀ j : Tip, cWord [0] j = Shell.perm 1 j) i
  edges := rfl

def b : Segment where
  sideB := true
  word := [1]
  corner := 2
  edge := eWord [1]
  price := 1
  small := by decide
  hit := by decide +kernel
  corners := by funext i; exact (by decide +kernel :
    ∀ j : Tip, cWord [1] j = Shell.perm 2 j) i
  edges := rfl

def args : List (List Move × List Segment) := [([], []), ([], [a,b])]
def seams : List Seam := args.map (fun z => fullTail z.1 z.2)

theorem control :
    (endpoints seams).Nodup ∧ (endpoints seams).length = 1866240 ∧
      ∀ t ∈ endpoints seams, legal t ∧ within t 13 := by
  have sep : (args.map (fun z => score (original (fullTail z.1 z.2)))).Nodup := by
    decide +kernel
  have budget : ∀ z ∈ args, z.1.length + cost z.2 + 11 ≤ 13 := by
    simp [args, cost, a, b]
  obtain ⟨hn,hl,hs⟩ := full_tail_panel score (fun h => score_reaches h) 13 args sep budget
  exact ⟨hn,by simpa [seams, args] using hl,hs⟩

#print axioms control
end Fto.Construct23.PricedSeamControl
