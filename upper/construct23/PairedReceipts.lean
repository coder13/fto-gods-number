import Fto.Model
namespace Fto.Construct23.PairedReceipts
set_option maxHeartbeats 0

def target0 : State := fun j => [1, 4, 0, 3, 1, 7, 2, 4, 3, 0, 6, 5, 4, 2, 6, 0, 2, 7, 5, 6, 5, 7, 1, 3, 24, 25, 26, 27, 28, 29, 30, 32, 33, 31, 34, 35, 36, 36, 37, 37, 37, 38, 38, 41, 36, 43, 39, 43, 40, 39, 39, 41, 41, 38, 42, 42, 42, 43, 40, 40].getD j.val 0
theorem receipt0 : within target0 23 := by
  refine ⟨[12, 15, 9, 13, 1, 4, 9, 5, 9, 8, 12, 11, 7, 3, 13, 11, 15, 3, 4, 7, 5, 0], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target0 [12, 15, 9, 13, 1, 4, 9, 5, 9, 8, 12, 11, 7, 3, 13, 11, 15, 3, 4, 7, 5, 0] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target1 : State := fun j => [1, 7, 2, 4, 0, 3, 1, 4, 6, 5, 3, 0, 3, 5, 7, 1, 5, 6, 2, 7, 0, 4, 2, 6, 24, 25, 26, 27, 28, 29, 30, 32, 33, 31, 34, 35, 36, 36, 37, 37, 37, 38, 38, 41, 36, 43, 39, 43, 40, 39, 39, 41, 41, 38, 42, 42, 42, 43, 40, 40].getD j.val 0
theorem receipt1 : within target1 23 := by
  refine ⟨[12, 15, 12, 1, 7, 9, 4, 1, 7, 9, 4, 1, 0, 2, 7, 3, 15, 10, 7, 11, 7, 8], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target1 [12, 15, 12, 1, 7, 9, 4, 1, 7, 9, 4, 1, 0, 2, 7, 3, 15, 10, 7, 11, 7, 8] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target2 : State := fun j => [1, 7, 2, 4, 5, 3, 0, 6, 4, 2, 6, 0, 7, 5, 6, 2, 0, 3, 1, 4, 1, 3, 5, 7, 24, 25, 26, 27, 28, 29, 30, 32, 33, 31, 34, 35, 36, 36, 37, 37, 37, 38, 38, 41, 36, 43, 39, 43, 40, 39, 39, 41, 41, 38, 42, 42, 42, 43, 40, 40].getD j.val 0
theorem receipt2 : within target2 23 := by
  refine ⟨[12, 15, 6, 4, 11, 6, 3, 6, 1, 10, 4, 2, 6, 10, 4, 2, 6, 10, 4, 2, 6, 7], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target2 [12, 15, 6, 4, 11, 6, 3, 6, 1, 10, 4, 2, 6, 10, 4, 2, 6, 10, 4, 2, 6, 7] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target3 : State := fun j => [1, 7, 2, 4, 5, 6, 2, 7, 4, 2, 6, 0, 3, 5, 7, 1, 0, 3, 1, 4, 0, 6, 5, 3, 24, 25, 26, 27, 28, 29, 30, 32, 33, 31, 34, 35, 36, 36, 37, 37, 37, 38, 38, 41, 36, 43, 39, 43, 40, 39, 39, 41, 41, 38, 42, 42, 42, 43, 40, 40].getD j.val 0
theorem receipt3 : within target3 23 := by
  refine ⟨[12, 15, 9, 13, 1, 4, 9, 5, 9, 7, 14, 13, 9, 10, 5, 2, 6, 10, 13, 2, 1, 5], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target3 [12, 15, 9, 13, 1, 4, 9, 5, 9, 7, 14, 13, 9, 10, 5, 2, 6, 10, 13, 2, 1, 5] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target4 : State := fun j => [2, 4, 1, 7, 0, 6, 5, 3, 4, 0, 3, 1, 7, 1, 3, 5, 0, 4, 2, 6, 2, 7, 5, 6, 24, 25, 26, 27, 28, 29, 30, 32, 33, 31, 34, 35, 36, 36, 37, 37, 37, 38, 38, 41, 36, 43, 39, 43, 40, 39, 39, 41, 41, 38, 42, 42, 42, 43, 40, 40].getD j.val 0
theorem receipt4 : within target4 23 := by
  refine ⟨[12, 15, 1, 15, 9, 12, 1, 15, 9, 12, 8, 6, 0, 4, 8, 6, 0, 4, 8, 6, 0, 4, 1], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target4 [12, 15, 1, 15, 9, 12, 1, 15, 9, 12, 8, 6, 0, 4, 8, 6, 0, 4, 8, 6, 0, 4, 1] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target5 : State := fun j => [0, 4, 2, 6, 1, 7, 2, 4, 7, 1, 3, 5, 3, 0, 6, 5, 1, 4, 0, 3, 2, 7, 5, 6, 24, 26, 34, 27, 30, 31, 32, 35, 28, 33, 25, 29, 37, 41, 36, 41, 37, 38, 38, 36, 41, 39, 39, 39, 40, 40, 40, 38, 37, 36, 42, 42, 42, 43, 43, 43].getD j.val 0
theorem receipt5 : within target5 23 := by
  refine ⟨[11, 14, 3, 7, 3, 8, 11, 7, 3, 0, 3, 8, 6, 0, 4, 8, 6, 0, 4, 8, 6, 0, 4], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target5 [11, 14, 3, 7, 3, 8, 11, 7, 3, 0, 3, 8, 6, 0, 4, 8, 6, 0, 4, 8, 6, 0, 4] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

def target6 : State := fun j => [0, 4, 2, 6, 2, 4, 1, 7, 3, 5, 7, 1, 3, 0, 6, 5, 0, 3, 1, 4, 5, 6, 2, 7, 24, 26, 34, 27, 30, 31, 32, 35, 28, 33, 25, 29, 37, 41, 36, 41, 37, 38, 38, 36, 41, 39, 39, 39, 40, 40, 40, 38, 37, 36, 42, 42, 42, 43, 43, 43].getD j.val 0
theorem receipt6 : within target6 23 := by
  refine ⟨[14, 15, 6, 3, 6, 10, 14, 3, 6, 2, 6, 13, 7, 5, 6, 13, 7, 5, 6, 13, 7, 5, 6], by decide, ?_⟩
  refine ⟨0, ?_⟩
  have h : ∀ j : Site, run target6 [14, 15, 6, 3, 6, 10, 14, 3, 6, 2, 6, 13, 7, 5, 6, 13, 7, 5, 6, 13, 7, 5, 6] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by
    decide +kernel
  exact funext h

end Fto.Construct23.PairedReceipts
