import Fto.Model

/-! Full-state witnesses from the frozen rewrite target panel. -/
namespace Fto.Construct23.RewriteReceipts
set_option maxHeartbeats 0

def target0 : State := fun j => [0, 4, 2, 6, 1, 7, 2, 4, 7, 1, 3, 5, 6, 2, 7, 5, 0, 6, 5, 3, 1, 4, 0, 3, 24, 25, 27, 26, 30, 31, 35, 32, 33, 28, 29, 34, 38, 38, 38, 41, 41, 41, 36, 36, 36, 39, 43, 42, 42, 39, 39, 37, 37, 37, 40, 42, 43, 40, 43, 40].getD j.val 0

theorem receipt0 : within target0 23 := by
  refine ⟨[5, 10, 8, 13, 9, 3, 10, 0, 6, 3, 10, 6, 4, 7, 6, 8, 6, 8, 3, 5, 2, 4, 13], by decide, ?_⟩
  refine ⟨6, ?_⟩
  have h : ∀ j : Site, run target0 [5, 10, 8, 13, 9, 3, 10, 0, 6, 3, 10, 6, 4, 7, 6, 8, 6, 8, 3, 5, 2, 4, 13] j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by
    decide +kernel
  exact funext h

def target1 : State := fun j => [0, 4, 2, 6, 1, 3, 5, 7, 3, 0, 6, 5, 4, 0, 3, 1, 2, 7, 5, 6, 2, 4, 1, 7, 24, 25, 27, 26, 30, 35, 29, 32, 33, 28, 31, 34, 41, 41, 41, 38, 38, 38, 37, 37, 37, 39, 39, 43, 43, 40, 40, 36, 36, 36, 39, 40, 42, 42, 42, 43].getD j.val 0

theorem receipt1 : within target1 23 := by
  refine ⟨[9, 2, 8, 9, 12, 9, 8, 6, 11, 0, 9, 13, 7, 5, 9, 12, 3, 10, 6, 12, 6, 15, 12], by decide, ?_⟩
  refine ⟨10, ?_⟩
  have h : ∀ j : Site, run target1 [9, 2, 8, 9, 12, 9, 8, 6, 11, 0, 9, 13, 7, 5, 9, 12, 3, 10, 6, 12, 6, 15, 12] j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by
    decide +kernel
  exact funext h

#print axioms receipt0
end Fto.Construct23.RewriteReceipts
