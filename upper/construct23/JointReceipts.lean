import Fto.Model
namespace Fto.Construct23.JointReceipts
set_option maxHeartbeats 0

def target0 : State := fun j => [0, 4, 2, 6, 5, 7, 1, 3, 7, 2, 4, 1, 3, 0, 6, 5, 2, 7, 5, 6, 1, 4, 0, 3, 24, 26, 34, 27, 30, 31, 32, 35, 28, 33, 25, 29, 37, 41, 36, 41, 37, 38, 38, 36, 41, 39, 39, 39, 40, 40, 40, 38, 37, 36, 42, 42, 42, 43, 43, 43].getD j.val 0
theorem receipt0 : within target0 23 := by
  refine ⟨[15, 11, 7, 2, 14, 0, 6, 2, 14, 0, 6, 2, 14, 1, 7, 6, 15, 9, 7, 14, 0, 7], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target0 [15, 11, 7, 2, 14, 0, 6, 2, 14, 0, 6, 2, 14, 1, 7, 6, 15, 9, 7, 14, 0, 7] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target1 : State := fun j => [0, 6, 5, 3, 1, 7, 2, 4, 4, 0, 3, 1, 4, 2, 6, 0, 5, 7, 1, 3, 5, 6, 2, 7, 24, 26, 34, 27, 30, 31, 32, 35, 28, 33, 25, 29, 37, 41, 36, 41, 37, 38, 38, 36, 41, 39, 39, 39, 40, 40, 40, 38, 37, 36, 42, 42, 42, 43, 43, 43].getD j.val 0
theorem receipt1 : within target1 23 := by
  refine ⟨[15, 11, 14, 7, 5, 3, 14, 11, 6, 13, 4, 1, 4, 5, 14, 12, 6, 13, 9, 11, 12, 3, 15], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target1 [15, 11, 14, 7, 5, 3, 14, 11, 6, 13, 4, 1, 4, 5, 14, 12, 6, 13, 9, 11, 12, 3, 15] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target2 : State := fun j => [0, 6, 5, 3, 2, 7, 5, 6, 7, 2, 4, 1, 4, 2, 6, 0, 1, 3, 5, 7, 1, 4, 0, 3, 24, 26, 34, 27, 30, 31, 32, 35, 28, 33, 25, 29, 37, 41, 36, 41, 37, 38, 38, 36, 41, 39, 39, 39, 40, 40, 40, 38, 37, 36, 42, 42, 42, 43, 43, 43].getD j.val 0
theorem receipt2 : within target2 23 := by
  refine ⟨[15, 11, 14, 7, 5, 3, 14, 11, 6, 13, 2, 1, 13, 10, 5, 9, 15, 1, 13, 2, 5, 9, 10], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target2 [15, 11, 14, 7, 5, 3, 14, 11, 6, 13, 2, 1, 13, 10, 5, 9, 15, 1, 13, 2, 5, 9, 10] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

end Fto.Construct23.JointReceipts
