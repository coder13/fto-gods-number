import Fto.Model

/-! Full-state witnesses from the frozen rewrite target panel. -/
namespace Fto.Construct23.LongRewriteReceipts
set_option maxHeartbeats 0

def target0 : State := fun j => [0, 3, 1, 4, 5, 3, 0, 6, 7, 5, 6, 2, 7, 1, 3, 5, 2, 6, 0, 4, 1, 7, 2, 4, 24, 25, 26, 27, 28, 30, 33, 31, 35, 34, 29, 32, 38, 38, 38, 41, 37, 37, 36, 36, 36, 43, 39, 39, 42, 42, 42, 41, 37, 41, 40, 43, 39, 40, 43, 40].getD j.val 0

theorem receipt0 : within target0 23 := by
  refine ⟨[0, 13, 2, 5, 15, 0, 3, 15, 0, 3, 15, 4, 0, 11, 1, 0, 12, 11, 14, 4, 15, 3, 12], by decide, ?_⟩
  refine ⟨1, ?_⟩
  have h : ∀ j : Site, run target0 [0, 13, 2, 5, 15, 0, 3, 15, 0, 3, 15, 4, 0, 11, 1, 0, 12, 11, 14, 4, 15, 3, 12] j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by
    decide +kernel
  exact funext h

def target1 : State := fun j => [2, 6, 0, 4, 5, 7, 1, 3, 6, 2, 7, 5, 6, 5, 3, 0, 0, 3, 1, 4, 1, 7, 2, 4, 24, 25, 27, 26, 30, 35, 29, 32, 33, 28, 31, 34, 36, 36, 36, 37, 37, 37, 38, 38, 38, 40, 42, 40, 40, 39, 43, 41, 41, 41, 42, 43, 43, 39, 42, 39].getD j.val 0

theorem receipt1 : within target1 23 := by
  refine ⟨[13, 0, 1, 0, 2, 1, 4, 13, 1, 14, 13, 14, 4, 2, 9, 10, 9, 13, 14, 4, 15, 3], by decide, ?_⟩
  refine ⟨1, ?_⟩
  have h : ∀ j : Site, run target1 [13, 0, 1, 0, 2, 1, 4, 13, 1, 14, 13, 14, 4, 2, 9, 10, 9, 13, 14, 4, 15, 3] j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by
    decide +kernel
  exact funext h

#print axioms receipt0
end Fto.Construct23.LongRewriteReceipts
