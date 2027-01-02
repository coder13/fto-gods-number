import Fto.Lower.StripeSchedule
namespace Fto.Lower.BlockExample
open LegalCoordinates BlockLadder GlobalCheckerBBridge GlobalCheckerCornerCriterion
open RegionMass (Sound HasMass)
open Algebra (Shift cWord)

def root (r : Fin 12) (w : List Move) : Position :=
  ⟨_,legal_run (Physical.Frames.reachable r) w⟩

def x : List Move := [2,7,13,8,6,15,4,7,7,14,15,7,10]
def y : List Move := [2,7,13,8,11,12,7,3,12,6,11,14,10]
def d : List Shift := [3,0,3,2,4,3,4,6]
def z : List Move := [7,1,15,13,10,4,3,15,11,7,11,0,8]
def v : List Move := [7,1,15,13,3,10,4,7,7,4,7,0,8]
def e : List Shift := [1,0,3,6,3,0,3,2]

theorem diff (w : List Shift) (h : ∃ i, cWord w (cWord w i) ≠ i) :
    ¬exceptional (cWord w) := by
  obtain ⟨i,g⟩ := h
  exact fun a => g (square a i)

theorem first : Sound (region (root 2 x)) 23 := by
  apply transfer
  exact fun w => coverAligned 2 2 x y d w (by decide) (by decide)
    (funext (by decide +kernel)) (diff _ (by decide +kernel))

theorem second : Sound (region (root 0 z)) 23 := by
  apply transfer
  exact fun w => coverAligned 0 0 z v e w (by decide) (by decide)
    (funext (by decide +kernel)) (diff _ (by decide +kernel))

theorem disjoint : apart (root 2 x) (root 0 z) := by
  have test : matchesBlock (root 2 x).val (root 0 z).val = false := by decide +kernel
  intro b
  exact Bool.noConfusion (test.symm.trans ((matches_iff _ _).mpr b))

theorem certified : HasMass (unionOf [root 2 x,root 0 z]) 1866240 ∧
    Sound (unionOf [root 2 x,root 0 z]) 23 := by
  constructor
  · exact account (xs:=[root 2 x,root 0 z]) (by simp [disjoint])
  · apply solvedUnion
    intro s h
    simp at h
    rcases h with rfl|rfl
    · exact first
    · exact second

#print axioms certified
end Fto.Lower.BlockExample
