import Fto.Lower.GlobalCheckerWeighted
namespace Fto.Lower.WeightedListConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerWeighted
set_option maxHeartbeats 2000000000
def a0 : List Move := ([0,1,12,15,14,7,2,15,4,6,13,9,9] : List Nat).map (Fin.ofNat 16)

def v0_0 : List Move := ([0,1,12,15,14,7,2,15,4,6,2,13,1,0] : List Nat).map (Fin.ofNat 16)
def d0_0 : List Shift := ([5,3,2,7,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq0_0 : run (run (Fto.Orbit.frame 0) a0) ((d0_0).map move) =
    run (Fto.Orbit.frame 0) v0_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a0) ((d0_0).map move) k =
      run (Fto.Orbit.frame 0) v0_0 k := by decide +kernel
  exact h k

def v0_1 : List Move := ([0,1,12,15,14,7,2,15,4,6,8,2,13,0] : List Nat).map (Fin.ofNat 16)
def d0_1 : List Shift := ([5,3,4,2,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq0_1 : run (run (Fto.Orbit.frame 0) a0) ((d0_1).map move) =
    run (Fto.Orbit.frame 0) v0_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a0) ((d0_1).map move) k =
      run (Fto.Orbit.frame 0) v0_1 k := by decide +kernel
  exact h k
def ds0 : List (List Shift) := [d0_0,d0_1]
theorem clear0 : clearsList ds0 := by unfold clearsList; decide +kernel
theorem valid0 (d : List Shift) (hd : d ∈ ds0) :
    within (run (run (Fto.Orbit.frame 0) a0) (d.map move)) 14 := by
  simp only [ds0,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq0_0]
    exact frameBound 0 v0_0 14 (by decide)
  · rw [eq0_1]
    exact frameBound 0 v0_1 14 (by decide)
theorem covered0 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a0) (w.map move)) 23 :=
  weightedList ds0 (frameBound 0 a0 13 (by decide)) (valid0) clear0 w
def a1 : List Move := ([0,5,14,4,0,11,10,0,14,3,12,4,5] : List Nat).map (Fin.ofNat 16)

def v1_0 : List Move := ([0,5,14,4,0,11,10,0,14,3,5,2,0,10] : List Nat).map (Fin.ofNat 16)
def d1_0 : List Shift := ([2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq1_0 : run (run (Fto.Orbit.frame 0) a1) ((d1_0).map move) =
    run (Fto.Orbit.frame 0) v1_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a1) ((d1_0).map move) k =
      run (Fto.Orbit.frame 0) v1_0 k := by decide +kernel
  exact h k

def v1_1 : List Move := ([0,5,14,4,0,11,10,0,14,3,5,2,8,10] : List Nat).map (Fin.ofNat 16)
def d1_1 : List Shift := ([2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq1_1 : run (run (Fto.Orbit.frame 0) a1) ((d1_1).map move) =
    run (Fto.Orbit.frame 0) v1_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a1) ((d1_1).map move) k =
      run (Fto.Orbit.frame 0) v1_1 k := by decide +kernel
  exact h k
def ds1 : List (List Shift) := [d1_0,d1_1]
theorem clear1 : clearsList ds1 := by unfold clearsList; decide +kernel
theorem valid1 (d : List Shift) (hd : d ∈ ds1) :
    within (run (run (Fto.Orbit.frame 0) a1) (d.map move)) 14 := by
  simp only [ds1,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq1_0]
    exact frameBound 0 v1_0 14 (by decide)
  · rw [eq1_1]
    exact frameBound 0 v1_1 14 (by decide)
theorem covered1 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a1) (w.map move)) 23 :=
  weightedList ds1 (frameBound 0 a1 13 (by decide)) (valid1) clear1 w
def a2 : List Move := ([1,0,1,6,10,0,6,4,8,7,10,11,2] : List Nat).map (Fin.ofNat 16)

def v2_0 : List Move := ([1,0,1,6,10,0,6,4,8,7,2,11,5,10] : List Nat).map (Fin.ofNat 16)
def d2_0 : List Shift := ([2,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq2_0 : run (run (Fto.Orbit.frame 0) a2) ((d2_0).map move) =
    run (Fto.Orbit.frame 0) v2_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a2) ((d2_0).map move) k =
      run (Fto.Orbit.frame 0) v2_0 k := by decide +kernel
  exact h k

def v2_1 : List Move := ([1,0,1,6,10,0,6,4,8,7,2,11,13,10] : List Nat).map (Fin.ofNat 16)
def d2_1 : List Shift := ([2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq2_1 : run (run (Fto.Orbit.frame 0) a2) ((d2_1).map move) =
    run (Fto.Orbit.frame 0) v2_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a2) ((d2_1).map move) k =
      run (Fto.Orbit.frame 0) v2_1 k := by decide +kernel
  exact h k
def ds2 : List (List Shift) := [d2_0,d2_1]
theorem clear2 : clearsList ds2 := by unfold clearsList; decide +kernel
theorem valid2 (d : List Shift) (hd : d ∈ ds2) :
    within (run (run (Fto.Orbit.frame 0) a2) (d.map move)) 14 := by
  simp only [ds2,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq2_0]
    exact frameBound 0 v2_0 14 (by decide)
  · rw [eq2_1]
    exact frameBound 0 v2_1 14 (by decide)
theorem covered2 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a2) (w.map move)) 23 :=
  weightedList ds2 (frameBound 0 a2 13 (by decide)) (valid2) clear2 w
def a3 : List Move := ([7,5,15,6,7,11,9,10,4,7,5,2,2] : List Nat).map (Fin.ofNat 16)

def v3_0 : List Move := ([7,5,15,6,7,11,9,10,4,7,1,0,9,5] : List Nat).map (Fin.ofNat 16)
def d3_0 : List Shift := ([5,2,1,7,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq3_0 : run (run (Fto.Orbit.frame 0) a3) ((d3_0).map move) =
    run (Fto.Orbit.frame 0) v3_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a3) ((d3_0).map move) k =
      run (Fto.Orbit.frame 0) v3_0 k := by decide +kernel
  exact h k

def v3_1 : List Move := ([7,5,15,6,7,11,9,10,4,7,1,5,10,0] : List Nat).map (Fin.ofNat 16)
def d3_1 : List Shift := ([2,1,6,3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq3_1 : run (run (Fto.Orbit.frame 0) a3) ((d3_1).map move) =
    run (Fto.Orbit.frame 0) v3_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a3) ((d3_1).map move) k =
      run (Fto.Orbit.frame 0) v3_1 k := by decide +kernel
  exact h k
def ds3 : List (List Shift) := [d3_0,d3_1]
theorem clear3 : clearsList ds3 := by unfold clearsList; decide +kernel
theorem valid3 (d : List Shift) (hd : d ∈ ds3) :
    within (run (run (Fto.Orbit.frame 0) a3) (d.map move)) 14 := by
  simp only [ds3,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq3_0]
    exact frameBound 0 v3_0 14 (by decide)
  · rw [eq3_1]
    exact frameBound 0 v3_1 14 (by decide)
theorem covered3 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a3) (w.map move)) 23 :=
  weightedList ds3 (frameBound 0 a3 13 (by decide)) (valid3) clear3 w
def a4 : List Move := ([8,1,7,13,14,2,3,9,10,14,0,2,2] : List Nat).map (Fin.ofNat 16)

def v4_0 : List Move := ([8,1,7,13,14,2,3,9,10,14,5,10,1,13] : List Nat).map (Fin.ofNat 16)
def d4_0 : List Shift := ([2,4,3,6,1,7] : List Nat).map (Fin.ofNat 8)
theorem eq4_0 : run (run (Fto.Orbit.frame 0) a4) ((d4_0).map move) =
    run (Fto.Orbit.frame 0) v4_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a4) ((d4_0).map move) k =
      run (Fto.Orbit.frame 0) v4_0 k := by decide +kernel
  exact h k

def v4_1 : List Move := ([8,1,7,13,14,2,3,9,10,14,10,1,13,9] : List Nat).map (Fin.ofNat 16)
def d4_1 : List Shift := ([4,1,6,7,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq4_1 : run (run (Fto.Orbit.frame 0) a4) ((d4_1).map move) =
    run (Fto.Orbit.frame 0) v4_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a4) ((d4_1).map move) k =
      run (Fto.Orbit.frame 0) v4_1 k := by decide +kernel
  exact h k
def ds4 : List (List Shift) := [d4_0,d4_1]
theorem clear4 : clearsList ds4 := by unfold clearsList; decide +kernel
theorem valid4 (d : List Shift) (hd : d ∈ ds4) :
    within (run (run (Fto.Orbit.frame 0) a4) (d.map move)) 14 := by
  simp only [ds4,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq4_0]
    exact frameBound 0 v4_0 14 (by decide)
  · rw [eq4_1]
    exact frameBound 0 v4_1 14 (by decide)
theorem covered4 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a4) (w.map move)) 23 :=
  weightedList ds4 (frameBound 0 a4 13 (by decide)) (valid4) clear4 w
def a5 : List Move := ([9,7,10,5,1,12,2,0,3,5,8,13,13] : List Nat).map (Fin.ofNat 16)

def v5_0 : List Move := ([9,7,10,5,1,12,2,0,3,5,5,9,2,1] : List Nat).map (Fin.ofNat 16)
def d5_0 : List Shift := ([0,5,3,2,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq5_0 : run (run (Fto.Orbit.frame 0) a5) ((d5_0).map move) =
    run (Fto.Orbit.frame 0) v5_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a5) ((d5_0).map move) k =
      run (Fto.Orbit.frame 0) v5_0 k := by decide +kernel
  exact h k

def v5_1 : List Move := ([9,7,10,5,1,12,2,0,3,5,9,2,8,1] : List Nat).map (Fin.ofNat 16)
def d5_1 : List Shift := ([7,0,5,2,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq5_1 : run (run (Fto.Orbit.frame 0) a5) ((d5_1).map move) =
    run (Fto.Orbit.frame 0) v5_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a5) ((d5_1).map move) k =
      run (Fto.Orbit.frame 0) v5_1 k := by decide +kernel
  exact h k

def v5_2 : List Move := ([9,7,10,5,1,12,2,0,3,5,9,5,8,2] : List Nat).map (Fin.ofNat 16)
def d5_2 : List Shift := ([7,0,5,3,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq5_2 : run (run (Fto.Orbit.frame 0) a5) ((d5_2).map move) =
    run (Fto.Orbit.frame 0) v5_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a5) ((d5_2).map move) k =
      run (Fto.Orbit.frame 0) v5_2 k := by decide +kernel
  exact h k

def v5_3 : List Move := ([9,7,10,5,1,12,2,0,3,5,10,5,9,2] : List Nat).map (Fin.ofNat 16)
def d5_3 : List Shift := ([7,0,6,3,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq5_3 : run (run (Fto.Orbit.frame 0) a5) ((d5_3).map move) =
    run (Fto.Orbit.frame 0) v5_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a5) ((d5_3).map move) k =
      run (Fto.Orbit.frame 0) v5_3 k := by decide +kernel
  exact h k

def v5_4 : List Move := ([9,7,10,5,1,12,2,0,3,5,10,9,2,8] : List Nat).map (Fin.ofNat 16)
def d5_4 : List Shift := ([2,7,6,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq5_4 : run (run (Fto.Orbit.frame 0) a5) ((d5_4).map move) =
    run (Fto.Orbit.frame 0) v5_4 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a5) ((d5_4).map move) k =
      run (Fto.Orbit.frame 0) v5_4 k := by decide +kernel
  exact h k
def ds5 : List (List Shift) := [d5_0,d5_1,d5_2,d5_3,d5_4]
theorem clear5 : clearsList ds5 := by unfold clearsList; decide +kernel
theorem valid5 (d : List Shift) (hd : d ∈ ds5) :
    within (run (run (Fto.Orbit.frame 0) a5) (d.map move)) 14 := by
  simp only [ds5,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl | rfl
  · rw [eq5_0]
    exact frameBound 0 v5_0 14 (by decide)
  · rw [eq5_1]
    exact frameBound 0 v5_1 14 (by decide)
  · rw [eq5_2]
    exact frameBound 0 v5_2 14 (by decide)
  · rw [eq5_3]
    exact frameBound 0 v5_3 14 (by decide)
  · rw [eq5_4]
    exact frameBound 0 v5_4 14 (by decide)
theorem covered5 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a5) (w.map move)) 23 :=
  weightedList ds5 (frameBound 0 a5 13 (by decide)) (valid5) clear5 w
def a6 : List Move := ([9,7,13,14,11,13,10,4,3,8,13,9,9] : List Nat).map (Fin.ofNat 16)

def v6_0 : List Move := ([9,7,13,14,11,13,10,4,3,8,2,13,1,0] : List Nat).map (Fin.ofNat 16)
def d6_0 : List Shift := ([5,3,2,7,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq6_0 : run (run (Fto.Orbit.frame 0) a6) ((d6_0).map move) =
    run (Fto.Orbit.frame 0) v6_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a6) ((d6_0).map move) k =
      run (Fto.Orbit.frame 0) v6_0 k := by decide +kernel
  exact h k

def v6_1 : List Move := ([9,7,13,14,11,13,10,4,3,8,8,2,13,0] : List Nat).map (Fin.ofNat 16)
def d6_1 : List Shift := ([5,3,4,2,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq6_1 : run (run (Fto.Orbit.frame 0) a6) ((d6_1).map move) =
    run (Fto.Orbit.frame 0) v6_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a6) ((d6_1).map move) k =
      run (Fto.Orbit.frame 0) v6_1 k := by decide +kernel
  exact h k
def ds6 : List (List Shift) := [d6_0,d6_1]
theorem clear6 : clearsList ds6 := by unfold clearsList; decide +kernel
theorem valid6 (d : List Shift) (hd : d ∈ ds6) :
    within (run (run (Fto.Orbit.frame 0) a6) (d.map move)) 14 := by
  simp only [ds6,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq6_0]
    exact frameBound 0 v6_0 14 (by decide)
  · rw [eq6_1]
    exact frameBound 0 v6_1 14 (by decide)
theorem covered6 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a6) (w.map move)) 23 :=
  weightedList ds6 (frameBound 0 a6 13 (by decide)) (valid6) clear6 w
def a7 : List Move := ([10,12,5,2,8,14,15,0,9,7,1,0,0] : List Nat).map (Fin.ofNat 16)

def v7_0 : List Move := ([10,12,5,2,8,14,15,0,9,7,5,1,8,2] : List Nat).map (Fin.ofNat 16)
def d7_0 : List Shift := ([0,5,3,1,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq7_0 : run (run (Fto.Orbit.frame 0) a7) ((d7_0).map move) =
    run (Fto.Orbit.frame 0) v7_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a7) ((d7_0).map move) k =
      run (Fto.Orbit.frame 0) v7_0 k := by decide +kernel
  exact h k

def v7_1 : List Move := ([10,12,5,2,8,14,15,0,9,7,13,1,8,10] : List Nat).map (Fin.ofNat 16)
def d7_1 : List Shift := ([0,5,7,1,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq7_1 : run (run (Fto.Orbit.frame 0) a7) ((d7_1).map move) =
    run (Fto.Orbit.frame 0) v7_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a7) ((d7_1).map move) k =
      run (Fto.Orbit.frame 0) v7_1 k := by decide +kernel
  exact h k
def ds7 : List (List Shift) := [d7_0,d7_1]
theorem clear7 : clearsList ds7 := by unfold clearsList; decide +kernel
theorem valid7 (d : List Shift) (hd : d ∈ ds7) :
    within (run (run (Fto.Orbit.frame 0) a7) (d.map move)) 14 := by
  simp only [ds7,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq7_0]
    exact frameBound 0 v7_0 14 (by decide)
  · rw [eq7_1]
    exact frameBound 0 v7_1 14 (by decide)
theorem covered7 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a7) (w.map move)) 23 :=
  weightedList ds7 (frameBound 0 a7 13 (by decide)) (valid7) clear7 w
def a8 : List Move := ([11,12,14,11,1,2,1,7,14,9,2,0,0] : List Nat).map (Fin.ofNat 16)

def v8_0 : List Move := ([11,12,14,11,1,2,1,7,14,9,1,5,9,2] : List Nat).map (Fin.ofNat 16)
def d8_0 : List Shift := ([0,1,6,3,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq8_0 : run (run (Fto.Orbit.frame 0) a8) ((d8_0).map move) =
    run (Fto.Orbit.frame 0) v8_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a8) ((d8_0).map move) k =
      run (Fto.Orbit.frame 0) v8_0 k := by decide +kernel
  exact h k

def v8_1 : List Move := ([11,12,14,11,1,2,1,7,14,9,1,8,5,9] : List Nat).map (Fin.ofNat 16)
def d8_1 : List Shift := ([0,6,1,4,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq8_1 : run (run (Fto.Orbit.frame 0) a8) ((d8_1).map move) =
    run (Fto.Orbit.frame 0) v8_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a8) ((d8_1).map move) k =
      run (Fto.Orbit.frame 0) v8_1 k := by decide +kernel
  exact h k

def v8_2 : List Move := ([11,12,14,11,1,2,1,7,14,9,5,8,2,9] : List Nat).map (Fin.ofNat 16)
def d8_2 : List Shift := ([0,6,3,4,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq8_2 : run (run (Fto.Orbit.frame 0) a8) ((d8_2).map move) =
    run (Fto.Orbit.frame 0) v8_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a8) ((d8_2).map move) k =
      run (Fto.Orbit.frame 0) v8_2 k := by decide +kernel
  exact h k
def ds8 : List (List Shift) := [d8_0,d8_1,d8_2]
theorem clear8 : clearsList ds8 := by unfold clearsList; decide +kernel
theorem valid8 (d : List Shift) (hd : d ∈ ds8) :
    within (run (run (Fto.Orbit.frame 0) a8) (d.map move)) 14 := by
  simp only [ds8,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl
  · rw [eq8_0]
    exact frameBound 0 v8_0 14 (by decide)
  · rw [eq8_1]
    exact frameBound 0 v8_1 14 (by decide)
  · rw [eq8_2]
    exact frameBound 0 v8_2 14 (by decide)
theorem covered8 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a8) (w.map move)) 23 :=
  weightedList ds8 (frameBound 0 a8 13 (by decide)) (valid8) clear8 w
def a9 : List Move := ([11,13,14,12,1,3,13,12,2,12,0,7,8] : List Nat).map (Fin.ofNat 16)

def v9_0 : List Move := ([11,13,14,12,1,3,13,12,2,12,7,1,5,9] : List Nat).map (Fin.ofNat 16)
def d9_0 : List Shift := ([1,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq9_0 : run (run (Fto.Orbit.frame 0) a9) ((d9_0).map move) =
    run (Fto.Orbit.frame 0) v9_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a9) ((d9_0).map move) k =
      run (Fto.Orbit.frame 0) v9_0 k := by decide +kernel
  exact h k

def v9_1 : List Move := ([11,13,14,12,1,3,13,12,2,12,7,1,13,9] : List Nat).map (Fin.ofNat 16)
def d9_1 : List Shift := ([1,7,5] : List Nat).map (Fin.ofNat 8)
theorem eq9_1 : run (run (Fto.Orbit.frame 0) a9) ((d9_1).map move) =
    run (Fto.Orbit.frame 0) v9_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a9) ((d9_1).map move) k =
      run (Fto.Orbit.frame 0) v9_1 k := by decide +kernel
  exact h k
def ds9 : List (List Shift) := [d9_0,d9_1]
theorem clear9 : clearsList ds9 := by unfold clearsList; decide +kernel
theorem valid9 (d : List Shift) (hd : d ∈ ds9) :
    within (run (run (Fto.Orbit.frame 0) a9) (d.map move)) 14 := by
  simp only [ds9,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq9_0]
    exact frameBound 0 v9_0 14 (by decide)
  · rw [eq9_1]
    exact frameBound 0 v9_1 14 (by decide)
theorem covered9 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a9) (w.map move)) 23 :=
  weightedList ds9 (frameBound 0 a9 13 (by decide)) (valid9) clear9 w
def a10 : List Move := ([13,1,5,15,1,13,1,4,9,12,1,0,0] : List Nat).map (Fin.ofNat 16)

def v10_0 : List Move := ([13,1,5,15,1,13,1,4,9,12,2,8,1,13] : List Nat).map (Fin.ofNat 16)
def d10_0 : List Shift := ([0,5,2,4,1,7] : List Nat).map (Fin.ofNat 8)
theorem eq10_0 : run (run (Fto.Orbit.frame 0) a10) ((d10_0).map move) =
    run (Fto.Orbit.frame 0) v10_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a10) ((d10_0).map move) k =
      run (Fto.Orbit.frame 0) v10_0 k := by decide +kernel
  exact h k

def v10_1 : List Move := ([13,1,5,15,1,13,1,4,9,12,2,13,1,10] : List Nat).map (Fin.ofNat 16)
def d10_1 : List Shift := ([0,5,2,7,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq10_1 : run (run (Fto.Orbit.frame 0) a10) ((d10_1).map move) =
    run (Fto.Orbit.frame 0) v10_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a10) ((d10_1).map move) k =
      run (Fto.Orbit.frame 0) v10_1 k := by decide +kernel
  exact h k

def v10_2 : List Move := ([13,1,5,15,1,13,1,4,9,12,8,2,13,10] : List Nat).map (Fin.ofNat 16)
def d10_2 : List Shift := ([0,5,4,2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq10_2 : run (run (Fto.Orbit.frame 0) a10) ((d10_2).map move) =
    run (Fto.Orbit.frame 0) v10_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a10) ((d10_2).map move) k =
      run (Fto.Orbit.frame 0) v10_2 k := by decide +kernel
  exact h k
def ds10 : List (List Shift) := [d10_0,d10_1,d10_2]
theorem clear10 : clearsList ds10 := by unfold clearsList; decide +kernel
theorem valid10 (d : List Shift) (hd : d ∈ ds10) :
    within (run (run (Fto.Orbit.frame 0) a10) (d.map move)) 14 := by
  simp only [ds10,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl
  · rw [eq10_0]
    exact frameBound 0 v10_0 14 (by decide)
  · rw [eq10_1]
    exact frameBound 0 v10_1 14 (by decide)
  · rw [eq10_2]
    exact frameBound 0 v10_2 14 (by decide)
theorem covered10 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a10) (w.map move)) 23 :=
  weightedList ds10 (frameBound 0 a10 13 (by decide)) (valid10) clear10 w
def a11 : List Move := ([13,4,11,2,8,6,10,12,1,11,8,15,0] : List Nat).map (Fin.ofNat 16)

def v11_0 : List Move := ([13,4,11,2,8,6,10,12,1,11,15,5,0,13] : List Nat).map (Fin.ofNat 16)
def d11_0 : List Shift := ([3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq11_0 : run (run (Fto.Orbit.frame 0) a11) ((d11_0).map move) =
    run (Fto.Orbit.frame 0) v11_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a11) ((d11_0).map move) k =
      run (Fto.Orbit.frame 0) v11_0 k := by decide +kernel
  exact h k

def v11_1 : List Move := ([13,4,11,2,8,6,10,12,1,11,15,5,8,13] : List Nat).map (Fin.ofNat 16)
def d11_1 : List Shift := ([3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq11_1 : run (run (Fto.Orbit.frame 0) a11) ((d11_1).map move) =
    run (Fto.Orbit.frame 0) v11_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a11) ((d11_1).map move) k =
      run (Fto.Orbit.frame 0) v11_1 k := by decide +kernel
  exact h k
def ds11 : List (List Shift) := [d11_0,d11_1]
theorem clear11 : clearsList ds11 := by unfold clearsList; decide +kernel
theorem valid11 (d : List Shift) (hd : d ∈ ds11) :
    within (run (run (Fto.Orbit.frame 0) a11) (d.map move)) 14 := by
  simp only [ds11,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq11_0]
    exact frameBound 0 v11_0 14 (by decide)
  · rw [eq11_1]
    exact frameBound 0 v11_1 14 (by decide)
theorem covered11 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a11) (w.map move)) 23 :=
  weightedList ds11 (frameBound 0 a11 13 (by decide)) (valid11) clear11 w
def a12 : List Move := ([15,10,11,1,15,13,15,12,12,13,1,0,0] : List Nat).map (Fin.ofNat 16)

def v12_0 : List Move := ([15,10,11,1,15,13,15,12,12,13,5,1,8,2] : List Nat).map (Fin.ofNat 16)
def d12_0 : List Shift := ([0,5,3,1,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq12_0 : run (run (Fto.Orbit.frame 0) a12) ((d12_0).map move) =
    run (Fto.Orbit.frame 0) v12_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a12) ((d12_0).map move) k =
      run (Fto.Orbit.frame 0) v12_0 k := by decide +kernel
  exact h k

def v12_1 : List Move := ([15,10,11,1,15,13,15,12,12,13,5,8,2,13] : List Nat).map (Fin.ofNat 16)
def d12_1 : List Shift := ([0,5,3,4,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq12_1 : run (run (Fto.Orbit.frame 0) a12) ((d12_1).map move) =
    run (Fto.Orbit.frame 0) v12_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a12) ((d12_1).map move) k =
      run (Fto.Orbit.frame 0) v12_1 k := by decide +kernel
  exact h k
def ds12 : List (List Shift) := [d12_0,d12_1]
theorem clear12 : clearsList ds12 := by unfold clearsList; decide +kernel
theorem valid12 (d : List Shift) (hd : d ∈ ds12) :
    within (run (run (Fto.Orbit.frame 0) a12) (d.map move)) 14 := by
  simp only [ds12,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq12_0]
    exact frameBound 0 v12_0 14 (by decide)
  · rw [eq12_1]
    exact frameBound 0 v12_1 14 (by decide)
theorem covered12 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a12) (w.map move)) 23 :=
  weightedList ds12 (frameBound 0 a12 13 (by decide)) (valid12) clear12 w
def a13 : List Move := ([1,13,10,0,7,2,6,4,5,3,5,4,13] : List Nat).map (Fin.ofNat 16)

def v13_0 : List Move := ([1,13,10,0,7,2,6,4,5,3,4,1,2,9] : List Nat).map (Fin.ofNat 16)
def d13_0 : List Shift := ([1,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq13_0 : run (run (Fto.Orbit.frame 1) a13) ((d13_0).map move) =
    run (Fto.Orbit.frame 1) v13_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a13) ((d13_0).map move) k =
      run (Fto.Orbit.frame 1) v13_0 k := by decide +kernel
  exact h k

def v13_1 : List Move := ([1,13,10,0,7,2,6,4,5,3,4,1,10,9] : List Nat).map (Fin.ofNat 16)
def d13_1 : List Shift := ([1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq13_1 : run (run (Fto.Orbit.frame 1) a13) ((d13_1).map move) =
    run (Fto.Orbit.frame 1) v13_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a13) ((d13_1).map move) k =
      run (Fto.Orbit.frame 1) v13_1 k := by decide +kernel
  exact h k
def ds13 : List (List Shift) := [d13_0,d13_1]
theorem clear13 : clearsList ds13 := by unfold clearsList; decide +kernel
theorem valid13 (d : List Shift) (hd : d ∈ ds13) :
    within (run (run (Fto.Orbit.frame 1) a13) (d.map move)) 14 := by
  simp only [ds13,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq13_0]
    exact frameBound 1 v13_0 14 (by decide)
  · rw [eq13_1]
    exact frameBound 1 v13_1 14 (by decide)
theorem covered13 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a13) (w.map move)) 23 :=
  weightedList ds13 (frameBound 1 a13 13 (by decide)) (valid13) clear13 w
def a14 : List Move := ([2,15,6,0,10,9,7,5,14,12,1,10,10] : List Nat).map (Fin.ofNat 16)

def v14_0 : List Move := ([2,15,6,0,10,9,7,5,14,12,0,13,8,1] : List Nat).map (Fin.ofNat 16)
def d14_0 : List Shift := ([1,6,5,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq14_0 : run (run (Fto.Orbit.frame 1) a14) ((d14_0).map move) =
    run (Fto.Orbit.frame 1) v14_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a14) ((d14_0).map move) k =
      run (Fto.Orbit.frame 1) v14_0 k := by decide +kernel
  exact h k

def v14_1 : List Move := ([2,15,6,0,10,9,7,5,14,12,2,8,13,0] : List Nat).map (Fin.ofNat 16)
def d14_1 : List Shift := ([0,6,5,2,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq14_1 : run (run (Fto.Orbit.frame 1) a14) ((d14_1).map move) =
    run (Fto.Orbit.frame 1) v14_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a14) ((d14_1).map move) k =
      run (Fto.Orbit.frame 1) v14_1 k := by decide +kernel
  exact h k
def ds14 : List (List Shift) := [d14_0,d14_1]
theorem clear14 : clearsList ds14 := by unfold clearsList; decide +kernel
theorem valid14 (d : List Shift) (hd : d ∈ ds14) :
    within (run (run (Fto.Orbit.frame 1) a14) (d.map move)) 14 := by
  simp only [ds14,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq14_0]
    exact frameBound 1 v14_0 14 (by decide)
  · rw [eq14_1]
    exact frameBound 1 v14_1 14 (by decide)
theorem covered14 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a14) (w.map move)) 23 :=
  weightedList ds14 (frameBound 1 a14 13 (by decide)) (valid14) clear14 w
def a15 : List Move := ([2,15,12,14,5,11,14,13,14,9,8,0,0] : List Nat).map (Fin.ofNat 16)

def v15_0 : List Move := ([2,15,12,14,5,11,14,13,14,9,0,13,1,5] : List Nat).map (Fin.ofNat 16)
def d15_0 : List Shift := ([7,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq15_0 : run (run (Fto.Orbit.frame 1) a15) ((d15_0).map move) =
    run (Fto.Orbit.frame 1) v15_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a15) ((d15_0).map move) k =
      run (Fto.Orbit.frame 1) v15_0 k := by decide +kernel
  exact h k

def v15_1 : List Move := ([2,15,12,14,5,11,14,13,14,9,0,13,9,5] : List Nat).map (Fin.ofNat 16)
def d15_1 : List Shift := ([7,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq15_1 : run (run (Fto.Orbit.frame 1) a15) ((d15_1).map move) =
    run (Fto.Orbit.frame 1) v15_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a15) ((d15_1).map move) k =
      run (Fto.Orbit.frame 1) v15_1 k := by decide +kernel
  exact h k

def v15_2 : List Move := ([2,15,12,14,5,11,14,13,14,9,5,2,13,0] : List Nat).map (Fin.ofNat 16)
def d15_2 : List Shift := ([4,3,2,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq15_2 : run (run (Fto.Orbit.frame 1) a15) ((d15_2).map move) =
    run (Fto.Orbit.frame 1) v15_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a15) ((d15_2).map move) k =
      run (Fto.Orbit.frame 1) v15_2 k := by decide +kernel
  exact h k

def v15_3 : List Move := ([2,15,12,14,5,11,14,13,14,9,5,10,13,0] : List Nat).map (Fin.ofNat 16)
def d15_3 : List Shift := ([4,3,6,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq15_3 : run (run (Fto.Orbit.frame 1) a15) ((d15_3).map move) =
    run (Fto.Orbit.frame 1) v15_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a15) ((d15_3).map move) k =
      run (Fto.Orbit.frame 1) v15_3 k := by decide +kernel
  exact h k
def ds15 : List (List Shift) := [d15_0,d15_1,d15_2,d15_3]
theorem clear15 : clearsList ds15 := by unfold clearsList; decide +kernel
theorem valid15 (d : List Shift) (hd : d ∈ ds15) :
    within (run (run (Fto.Orbit.frame 1) a15) (d.map move)) 14 := by
  simp only [ds15,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq15_0]
    exact frameBound 1 v15_0 14 (by decide)
  · rw [eq15_1]
    exact frameBound 1 v15_1 14 (by decide)
  · rw [eq15_2]
    exact frameBound 1 v15_2 14 (by decide)
  · rw [eq15_3]
    exact frameBound 1 v15_3 14 (by decide)
theorem covered15 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a15) (w.map move)) 23 :=
  weightedList ds15 (frameBound 1 a15 13 (by decide)) (valid15) clear15 w
def a16 : List Move := ([3,14,5,12,14,0,13,0,14,0,1,2,2] : List Nat).map (Fin.ofNat 16)

def v16_0 : List Move := ([3,14,5,12,14,0,13,0,14,0,0,1,10,5] : List Nat).map (Fin.ofNat 16)
def d16_0 : List Shift := ([5,2,0,6,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq16_0 : run (run (Fto.Orbit.frame 1) a16) ((d16_0).map move) =
    run (Fto.Orbit.frame 1) v16_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a16) ((d16_0).map move) k =
      run (Fto.Orbit.frame 1) v16_0 k := by decide +kernel
  exact h k

def v16_1 : List Move := ([3,14,5,12,14,0,13,0,14,0,0,5,8,1] : List Nat).map (Fin.ofNat 16)
def d16_1 : List Shift := ([4,2,0,5,3,1] : List Nat).map (Fin.ofNat 8)
theorem eq16_1 : run (run (Fto.Orbit.frame 1) a16) ((d16_1).map move) =
    run (Fto.Orbit.frame 1) v16_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a16) ((d16_1).map move) k =
      run (Fto.Orbit.frame 1) v16_1 k := by decide +kernel
  exact h k
def ds16 : List (List Shift) := [d16_0,d16_1]
theorem clear16 : clearsList ds16 := by unfold clearsList; decide +kernel
theorem valid16 (d : List Shift) (hd : d ∈ ds16) :
    within (run (run (Fto.Orbit.frame 1) a16) (d.map move)) 14 := by
  simp only [ds16,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq16_0]
    exact frameBound 1 v16_0 14 (by decide)
  · rw [eq16_1]
    exact frameBound 1 v16_1 14 (by decide)
theorem covered16 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a16) (w.map move)) 23 :=
  weightedList ds16 (frameBound 1 a16 13 (by decide)) (valid16) clear16 w
def a17 : List Move := ([4,3,6,7,10,0,7,3,0,14,0,2,2] : List Nat).map (Fin.ofNat 16)

def v17_0 : List Move := ([4,3,6,7,10,0,7,3,0,14,1,13,0,9] : List Nat).map (Fin.ofNat 16)
def d17_0 : List Shift := ([2,4,1,7,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq17_0 : run (run (Fto.Orbit.frame 1) a17) ((d17_0).map move) =
    run (Fto.Orbit.frame 1) v17_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a17) ((d17_0).map move) k =
      run (Fto.Orbit.frame 1) v17_0 k := by decide +kernel
  exact h k

def v17_1 : List Move := ([4,3,6,7,10,0,7,3,0,14,13,0,10,9] : List Nat).map (Fin.ofNat 16)
def d17_1 : List Shift := ([4,2,7,6,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq17_1 : run (run (Fto.Orbit.frame 1) a17) ((d17_1).map move) =
    run (Fto.Orbit.frame 1) v17_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a17) ((d17_1).map move) k =
      run (Fto.Orbit.frame 1) v17_1 k := by decide +kernel
  exact h k
def ds17 : List (List Shift) := [d17_0,d17_1]
theorem clear17 : clearsList ds17 := by unfold clearsList; decide +kernel
theorem valid17 (d : List Shift) (hd : d ∈ ds17) :
    within (run (run (Fto.Orbit.frame 1) a17) (d.map move)) 14 := by
  simp only [ds17,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq17_0]
    exact frameBound 1 v17_0 14 (by decide)
  · rw [eq17_1]
    exact frameBound 1 v17_1 14 (by decide)
theorem covered17 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a17) (w.map move)) 23 :=
  weightedList ds17 (frameBound 1 a17 13 (by decide)) (valid17) clear17 w
def a18 : List Move := ([4,9,5,6,4,9,0,1,9,12,9,13,13] : List Nat).map (Fin.ofNat 16)

def v18_0 : List Move := ([4,9,5,6,4,9,0,1,9,12,0,9,5,2] : List Nat).map (Fin.ofNat 16)
def d18_0 : List Shift := ([1,0,5,3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq18_0 : run (run (Fto.Orbit.frame 1) a18) ((d18_0).map move) =
    run (Fto.Orbit.frame 1) v18_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a18) ((d18_0).map move) k =
      run (Fto.Orbit.frame 1) v18_0 k := by decide +kernel
  exact h k

def v18_1 : List Move := ([4,9,5,6,4,9,0,1,9,12,5,10,0,2] : List Nat).map (Fin.ofNat 16)
def d18_1 : List Shift := ([1,6,3,0,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq18_1 : run (run (Fto.Orbit.frame 1) a18) ((d18_1).map move) =
    run (Fto.Orbit.frame 1) v18_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a18) ((d18_1).map move) k =
      run (Fto.Orbit.frame 1) v18_1 k := by decide +kernel
  exact h k

def v18_2 : List Move := ([4,9,5,6,4,9,0,1,9,12,8,5,10,0] : List Nat).map (Fin.ofNat 16)
def d18_2 : List Shift := ([7,1,4,3,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq18_2 : run (run (Fto.Orbit.frame 1) a18) ((d18_2).map move) =
    run (Fto.Orbit.frame 1) v18_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a18) ((d18_2).map move) k =
      run (Fto.Orbit.frame 1) v18_2 k := by decide +kernel
  exact h k

def v18_3 : List Move := ([4,9,5,6,4,9,0,1,9,12,8,9,5,10] : List Nat).map (Fin.ofNat 16)
def d18_3 : List Shift := ([1,7,4,3,5,6] : List Nat).map (Fin.ofNat 8)
theorem eq18_3 : run (run (Fto.Orbit.frame 1) a18) ((d18_3).map move) =
    run (Fto.Orbit.frame 1) v18_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a18) ((d18_3).map move) k =
      run (Fto.Orbit.frame 1) v18_3 k := by decide +kernel
  exact h k
def ds18 : List (List Shift) := [d18_0,d18_1,d18_2,d18_3]
theorem clear18 : clearsList ds18 := by unfold clearsList; decide +kernel
theorem valid18 (d : List Shift) (hd : d ∈ ds18) :
    within (run (run (Fto.Orbit.frame 1) a18) (d.map move)) 14 := by
  simp only [ds18,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq18_0]
    exact frameBound 1 v18_0 14 (by decide)
  · rw [eq18_1]
    exact frameBound 1 v18_1 14 (by decide)
  · rw [eq18_2]
    exact frameBound 1 v18_2 14 (by decide)
  · rw [eq18_3]
    exact frameBound 1 v18_3 14 (by decide)
theorem covered18 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a18) (w.map move)) 23 :=
  weightedList ds18 (frameBound 1 a18 13 (by decide)) (valid18) clear18 w
def a19 : List Move := ([9,0,12,9,10,15,4,5,9,6,13,1,1] : List Nat).map (Fin.ofNat 16)

def v19_0 : List Move := ([9,0,12,9,10,15,4,5,9,6,9,2,0,10] : List Nat).map (Fin.ofNat 16)
def d19_0 : List Shift := ([1,6,3,2,5,0] : List Nat).map (Fin.ofNat 8)
theorem eq19_0 : run (run (Fto.Orbit.frame 1) a19) ((d19_0).map move) =
    run (Fto.Orbit.frame 1) v19_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a19) ((d19_0).map move) k =
      run (Fto.Orbit.frame 1) v19_0 k := by decide +kernel
  exact h k

def v19_1 : List Move := ([9,0,12,9,10,15,4,5,9,6,10,0,2,13] : List Nat).map (Fin.ofNat 16)
def d19_1 : List Shift := ([1,6,3,0,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq19_1 : run (run (Fto.Orbit.frame 1) a19) ((d19_1).map move) =
    run (Fto.Orbit.frame 1) v19_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a19) ((d19_1).map move) k =
      run (Fto.Orbit.frame 1) v19_1 k := by decide +kernel
  exact h k
def ds19 : List (List Shift) := [d19_0,d19_1]
theorem clear19 : clearsList ds19 := by unfold clearsList; decide +kernel
theorem valid19 (d : List Shift) (hd : d ∈ ds19) :
    within (run (run (Fto.Orbit.frame 1) a19) (d.map move)) 14 := by
  simp only [ds19,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq19_0]
    exact frameBound 1 v19_0 14 (by decide)
  · rw [eq19_1]
    exact frameBound 1 v19_1 14 (by decide)
theorem covered19 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a19) (w.map move)) 23 :=
  weightedList ds19 (frameBound 1 a19 13 (by decide)) (valid19) clear19 w
def a20 : List Move := ([10,7,12,8,3,8,12,3,4,10,1,5,5] : List Nat).map (Fin.ofNat 16)

def v20_0 : List Move := ([10,7,12,8,3,8,12,3,4,10,0,13,1,10] : List Nat).map (Fin.ofNat 16)
def d20_0 : List Shift := ([3,5,0,7,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq20_0 : run (run (Fto.Orbit.frame 1) a20) ((d20_0).map move) =
    run (Fto.Orbit.frame 1) v20_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a20) ((d20_0).map move) k =
      run (Fto.Orbit.frame 1) v20_0 k := by decide +kernel
  exact h k

def v20_1 : List Move := ([10,7,12,8,3,8,12,3,4,10,2,0,10,1] : List Nat).map (Fin.ofNat 16)
def d20_1 : List Shift := ([6,3,2,5,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq20_1 : run (run (Fto.Orbit.frame 1) a20) ((d20_1).map move) =
    run (Fto.Orbit.frame 1) v20_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a20) ((d20_1).map move) k =
      run (Fto.Orbit.frame 1) v20_1 k := by decide +kernel
  exact h k

def v20_2 : List Move := ([10,7,12,8,3,8,12,3,4,10,2,13,0,10] : List Nat).map (Fin.ofNat 16)
def d20_2 : List Shift := ([3,5,2,7,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq20_2 : run (run (Fto.Orbit.frame 1) a20) ((d20_2).map move) =
    run (Fto.Orbit.frame 1) v20_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a20) ((d20_2).map move) k =
      run (Fto.Orbit.frame 1) v20_2 k := by decide +kernel
  exact h k
def ds20 : List (List Shift) := [d20_0,d20_1,d20_2]
theorem clear20 : clearsList ds20 := by unfold clearsList; decide +kernel
theorem valid20 (d : List Shift) (hd : d ∈ ds20) :
    within (run (run (Fto.Orbit.frame 1) a20) (d.map move)) 14 := by
  simp only [ds20,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl
  · rw [eq20_0]
    exact frameBound 1 v20_0 14 (by decide)
  · rw [eq20_1]
    exact frameBound 1 v20_1 14 (by decide)
  · rw [eq20_2]
    exact frameBound 1 v20_2 14 (by decide)
theorem covered20 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a20) (w.map move)) 23 :=
  weightedList ds20 (frameBound 1 a20 13 (by decide)) (valid20) clear20 w
def a21 : List Move := ([11,1,0,11,8,7,2,7,12,7,1,14,9] : List Nat).map (Fin.ofNat 16)

def v21_0 : List Move := ([11,1,0,11,8,7,2,7,12,7,14,2,1,10] : List Nat).map (Fin.ofNat 16)
def d21_0 : List Shift := ([2,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq21_0 : run (run (Fto.Orbit.frame 1) a21) ((d21_0).map move) =
    run (Fto.Orbit.frame 1) v21_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a21) ((d21_0).map move) k =
      run (Fto.Orbit.frame 1) v21_0 k := by decide +kernel
  exact h k

def v21_1 : List Move := ([11,1,0,11,8,7,2,7,12,7,14,2,9,10] : List Nat).map (Fin.ofNat 16)
def d21_1 : List Shift := ([2,5,6] : List Nat).map (Fin.ofNat 8)
theorem eq21_1 : run (run (Fto.Orbit.frame 1) a21) ((d21_1).map move) =
    run (Fto.Orbit.frame 1) v21_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a21) ((d21_1).map move) k =
      run (Fto.Orbit.frame 1) v21_1 k := by decide +kernel
  exact h k
def ds21 : List (List Shift) := [d21_0,d21_1]
theorem clear21 : clearsList ds21 := by unfold clearsList; decide +kernel
theorem valid21 (d : List Shift) (hd : d ∈ ds21) :
    within (run (run (Fto.Orbit.frame 1) a21) (d.map move)) 14 := by
  simp only [ds21,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq21_0]
    exact frameBound 1 v21_0 14 (by decide)
  · rw [eq21_1]
    exact frameBound 1 v21_1 14 (by decide)
theorem covered21 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a21) (w.map move)) 23 :=
  weightedList ds21 (frameBound 1 a21 13 (by decide)) (valid21) clear21 w
def a22 : List Move := ([11,8,12,14,13,7,1,12,6,2,3,11,2] : List Nat).map (Fin.ofNat 16)

def v22_0 : List Move := ([11,8,12,14,13,7,1,12,6,2,2,5,0,13] : List Nat).map (Fin.ofNat 16)
def d22_0 : List Shift := ([3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq22_0 : run (run (Fto.Orbit.frame 1) a22) ((d22_0).map move) =
    run (Fto.Orbit.frame 1) v22_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a22) ((d22_0).map move) k =
      run (Fto.Orbit.frame 1) v22_0 k := by decide +kernel
  exact h k

def v22_1 : List Move := ([11,8,12,14,13,7,1,12,6,2,2,5,8,13] : List Nat).map (Fin.ofNat 16)
def d22_1 : List Shift := ([3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq22_1 : run (run (Fto.Orbit.frame 1) a22) ((d22_1).map move) =
    run (Fto.Orbit.frame 1) v22_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a22) ((d22_1).map move) k =
      run (Fto.Orbit.frame 1) v22_1 k := by decide +kernel
  exact h k
def ds22 : List (List Shift) := [d22_0,d22_1]
theorem clear22 : clearsList ds22 := by unfold clearsList; decide +kernel
theorem valid22 (d : List Shift) (hd : d ∈ ds22) :
    within (run (run (Fto.Orbit.frame 1) a22) (d.map move)) 14 := by
  simp only [ds22,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq22_0]
    exact frameBound 1 v22_0 14 (by decide)
  · rw [eq22_1]
    exact frameBound 1 v22_1 14 (by decide)
theorem covered22 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a22) (w.map move)) 23 :=
  weightedList ds22 (frameBound 1 a22 13 (by decide)) (valid22) clear22 w
def a23 : List Move := ([12,1,6,12,0,4,15,13,14,15,2,0,0] : List Nat).map (Fin.ofNat 16)

def v23_0 : List Move := ([12,1,6,12,0,4,15,13,14,15,8,5,9,13] : List Nat).map (Fin.ofNat 16)
def d23_0 : List Shift := ([0,6,4,3,5,7] : List Nat).map (Fin.ofNat 8)
theorem eq23_0 : run (run (Fto.Orbit.frame 1) a23) ((d23_0).map move) =
    run (Fto.Orbit.frame 1) v23_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a23) ((d23_0).map move) k =
      run (Fto.Orbit.frame 1) v23_0 k := by decide +kernel
  exact h k

def v23_1 : List Move := ([12,1,6,12,0,4,15,13,14,15,9,2,8,13] : List Nat).map (Fin.ofNat 16)
def d23_1 : List Shift := ([0,6,5,2,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq23_1 : run (run (Fto.Orbit.frame 1) a23) ((d23_1).map move) =
    run (Fto.Orbit.frame 1) v23_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a23) ((d23_1).map move) k =
      run (Fto.Orbit.frame 1) v23_1 k := by decide +kernel
  exact h k
def ds23 : List (List Shift) := [d23_0,d23_1]
theorem clear23 : clearsList ds23 := by unfold clearsList; decide +kernel
theorem valid23 (d : List Shift) (hd : d ∈ ds23) :
    within (run (run (Fto.Orbit.frame 1) a23) (d.map move)) 14 := by
  simp only [ds23,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq23_0]
    exact frameBound 1 v23_0 14 (by decide)
  · rw [eq23_1]
    exact frameBound 1 v23_1 14 (by decide)
theorem covered23 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a23) (w.map move)) 23 :=
  weightedList ds23 (frameBound 1 a23 13 (by decide)) (valid23) clear23 w
def a24 : List Move := ([15,1,13,0,6,13,9,8,11,6,13,8,8] : List Nat).map (Fin.ofNat 16)

def v24_0 : List Move := ([15,1,13,0,6,13,9,8,11,6,0,10,1,2] : List Nat).map (Fin.ofNat 16)
def d24_0 : List Shift := ([4,3,0,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq24_0 : run (run (Fto.Orbit.frame 1) a24) ((d24_0).map move) =
    run (Fto.Orbit.frame 1) v24_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a24) ((d24_0).map move) k =
      run (Fto.Orbit.frame 1) v24_0 k := by decide +kernel
  exact h k

def v24_1 : List Move := ([15,1,13,0,6,13,9,8,11,6,9,0,10,1] : List Nat).map (Fin.ofNat 16)
def d24_1 : List Shift := ([4,3,5,0,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq24_1 : run (run (Fto.Orbit.frame 1) a24) ((d24_1).map move) =
    run (Fto.Orbit.frame 1) v24_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a24) ((d24_1).map move) k =
      run (Fto.Orbit.frame 1) v24_1 k := by decide +kernel
  exact h k
def ds24 : List (List Shift) := [d24_0,d24_1]
theorem clear24 : clearsList ds24 := by unfold clearsList; decide +kernel
theorem valid24 (d : List Shift) (hd : d ∈ ds24) :
    within (run (run (Fto.Orbit.frame 1) a24) (d.map move)) 14 := by
  simp only [ds24,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq24_0]
    exact frameBound 1 v24_0 14 (by decide)
  · rw [eq24_1]
    exact frameBound 1 v24_1 14 (by decide)
theorem covered24 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a24) (w.map move)) 23 :=
  weightedList ds24 (frameBound 1 a24 13 (by decide)) (valid24) clear24 w
def a25 : List Move := ([2,0,14,9,2,9,13,2,12,0,2,13,13] : List Nat).map (Fin.ofNat 16)

def v25_0 : List Move := ([2,0,14,9,2,9,13,2,12,0,0,9,8,2] : List Nat).map (Fin.ofNat 16)
def d25_0 : List Shift := ([2,7,6,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq25_0 : run (run (Fto.Orbit.frame 2) a25) ((d25_0).map move) =
    run (Fto.Orbit.frame 2) v25_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a25) ((d25_0).map move) k =
      run (Fto.Orbit.frame 2) v25_0 k := by decide +kernel
  exact h k

def v25_1 : List Move := ([2,0,14,9,2,9,13,2,12,0,5,8,9,0] : List Nat).map (Fin.ofNat 16)
def d25_1 : List Shift := ([0,7,6,3,4,5] : List Nat).map (Fin.ofNat 8)
theorem eq25_1 : run (run (Fto.Orbit.frame 2) a25) ((d25_1).map move) =
    run (Fto.Orbit.frame 2) v25_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a25) ((d25_1).map move) k =
      run (Fto.Orbit.frame 2) v25_1 k := by decide +kernel
  exact h k
def ds25 : List (List Shift) := [d25_0,d25_1]
theorem clear25 : clearsList ds25 := by unfold clearsList; decide +kernel
theorem valid25 (d : List Shift) (hd : d ∈ ds25) :
    within (run (run (Fto.Orbit.frame 2) a25) (d.map move)) 14 := by
  simp only [ds25,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq25_0]
    exact frameBound 2 v25_0 14 (by decide)
  · rw [eq25_1]
    exact frameBound 2 v25_1 14 (by decide)
theorem covered25 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a25) (w.map move)) 23 :=
  weightedList ds25 (frameBound 2 a25 13 (by decide)) (valid25) clear25 w
def a26 : List Move := ([2,0,14,9,2,9,13,2,12,0,2,11,10] : List Nat).map (Fin.ofNat 16)

def v26_0 : List Move := ([2,0,14,9,2,9,13,2,12,0,10,11,1,2] : List Nat).map (Fin.ofNat 16)
def d26_0 : List Shift := ([6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq26_0 : run (run (Fto.Orbit.frame 2) a26) ((d26_0).map move) =
    run (Fto.Orbit.frame 2) v26_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a26) ((d26_0).map move) k =
      run (Fto.Orbit.frame 2) v26_0 k := by decide +kernel
  exact h k

def v26_1 : List Move := ([2,0,14,9,2,9,13,2,12,0,10,11,9,2] : List Nat).map (Fin.ofNat 16)
def d26_1 : List Shift := ([6,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq26_1 : run (run (Fto.Orbit.frame 2) a26) ((d26_1).map move) =
    run (Fto.Orbit.frame 2) v26_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a26) ((d26_1).map move) k =
      run (Fto.Orbit.frame 2) v26_1 k := by decide +kernel
  exact h k
def ds26 : List (List Shift) := [d26_0,d26_1]
theorem clear26 : clearsList ds26 := by unfold clearsList; decide +kernel
theorem valid26 (d : List Shift) (hd : d ∈ ds26) :
    within (run (run (Fto.Orbit.frame 2) a26) (d.map move)) 14 := by
  simp only [ds26,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq26_0]
    exact frameBound 2 v26_0 14 (by decide)
  · rw [eq26_1]
    exact frameBound 2 v26_1 14 (by decide)
theorem covered26 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a26) (w.map move)) 23 :=
  weightedList ds26 (frameBound 2 a26 13 (by decide)) (valid26) clear26 w
def a27 : List Move := ([2,7,1,5,9,5,8,2,10,6,4,4,13] : List Nat).map (Fin.ofNat 16)

def v27_0 : List Move := ([2,7,1,5,9,5,8,2,10,6,12,5,0,5] : List Nat).map (Fin.ofNat 16)
def d27_0 : List Shift := ([7,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq27_0 : run (run (Fto.Orbit.frame 2) a27) ((d27_0).map move) =
    run (Fto.Orbit.frame 2) v27_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a27) ((d27_0).map move) k =
      run (Fto.Orbit.frame 2) v27_0 k := by decide +kernel
  exact h k

def v27_1 : List Move := ([2,7,1,5,9,5,8,2,10,6,12,5,8,5] : List Nat).map (Fin.ofNat 16)
def d27_1 : List Shift := ([7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq27_1 : run (run (Fto.Orbit.frame 2) a27) ((d27_1).map move) =
    run (Fto.Orbit.frame 2) v27_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a27) ((d27_1).map move) k =
      run (Fto.Orbit.frame 2) v27_1 k := by decide +kernel
  exact h k
def ds27 : List (List Shift) := [d27_0,d27_1]
theorem clear27 : clearsList ds27 := by unfold clearsList; decide +kernel
theorem valid27 (d : List Shift) (hd : d ∈ ds27) :
    within (run (run (Fto.Orbit.frame 2) a27) (d.map move)) 14 := by
  simp only [ds27,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq27_0]
    exact frameBound 2 v27_0 14 (by decide)
  · rw [eq27_1]
    exact frameBound 2 v27_1 14 (by decide)
theorem covered27 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a27) (w.map move)) 23 :=
  weightedList ds27 (frameBound 2 a27 13 (by decide)) (valid27) clear27 w
def a28 : List Move := ([2,8,13,6,15,11,4,10,7,2,14,6,9] : List Nat).map (Fin.ofNat 16)

def v28_0 : List Move := ([2,8,13,6,15,11,4,10,7,2,9,2,5,10] : List Nat).map (Fin.ofNat 16)
def d28_0 : List Shift := ([2,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq28_0 : run (run (Fto.Orbit.frame 2) a28) ((d28_0).map move) =
    run (Fto.Orbit.frame 2) v28_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a28) ((d28_0).map move) k =
      run (Fto.Orbit.frame 2) v28_0 k := by decide +kernel
  exact h k

def v28_1 : List Move := ([2,8,13,6,15,11,4,10,7,2,9,2,13,10] : List Nat).map (Fin.ofNat 16)
def d28_1 : List Shift := ([2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq28_1 : run (run (Fto.Orbit.frame 2) a28) ((d28_1).map move) =
    run (Fto.Orbit.frame 2) v28_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a28) ((d28_1).map move) k =
      run (Fto.Orbit.frame 2) v28_1 k := by decide +kernel
  exact h k

def v28_2 : List Move := ([2,8,13,6,15,11,4,10,7,2,10,0,2,9] : List Nat).map (Fin.ofNat 16)
def d28_2 : List Shift := ([1,6,0,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq28_2 : run (run (Fto.Orbit.frame 2) a28) ((d28_2).map move) =
    run (Fto.Orbit.frame 2) v28_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a28) ((d28_2).map move) k =
      run (Fto.Orbit.frame 2) v28_2 k := by decide +kernel
  exact h k

def v28_3 : List Move := ([2,8,13,6,15,11,4,10,7,2,10,8,2,9] : List Nat).map (Fin.ofNat 16)
def d28_3 : List Shift := ([1,6,4,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq28_3 : run (run (Fto.Orbit.frame 2) a28) ((d28_3).map move) =
    run (Fto.Orbit.frame 2) v28_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a28) ((d28_3).map move) k =
      run (Fto.Orbit.frame 2) v28_3 k := by decide +kernel
  exact h k
def ds28 : List (List Shift) := [d28_0,d28_1,d28_2,d28_3]
theorem clear28 : clearsList ds28 := by unfold clearsList; decide +kernel
theorem valid28 (d : List Shift) (hd : d ∈ ds28) :
    within (run (run (Fto.Orbit.frame 2) a28) (d.map move)) 14 := by
  simp only [ds28,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq28_0]
    exact frameBound 2 v28_0 14 (by decide)
  · rw [eq28_1]
    exact frameBound 2 v28_1 14 (by decide)
  · rw [eq28_2]
    exact frameBound 2 v28_2 14 (by decide)
  · rw [eq28_3]
    exact frameBound 2 v28_3 14 (by decide)
theorem covered28 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a28) (w.map move)) 23 :=
  weightedList ds28 (frameBound 2 a28 13 (by decide)) (valid28) clear28 w
def a29 : List Move := ([3,1,13,8,12,15,13,15,12,2,9,10,10] : List Nat).map (Fin.ofNat 16)

def v29_0 : List Move := ([3,1,13,8,12,15,13,15,12,2,2,8,5,0] : List Nat).map (Fin.ofNat 16)
def d29_0 : List Shift := ([1,4,2,3,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq29_0 : run (run (Fto.Orbit.frame 2) a29) ((d29_0).map move) =
    run (Fto.Orbit.frame 2) v29_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a29) ((d29_0).map move) k =
      run (Fto.Orbit.frame 2) v29_0 k := by decide +kernel
  exact h k

def v29_1 : List Move := ([3,1,13,8,12,15,13,15,12,2,5,9,2,0] : List Nat).map (Fin.ofNat 16)
def d29_1 : List Shift := ([1,6,3,2,5,0] : List Nat).map (Fin.ofNat 8)
theorem eq29_1 : run (run (Fto.Orbit.frame 2) a29) ((d29_1).map move) =
    run (Fto.Orbit.frame 2) v29_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a29) ((d29_1).map move) k =
      run (Fto.Orbit.frame 2) v29_1 k := by decide +kernel
  exact h k
def ds29 : List (List Shift) := [d29_0,d29_1]
theorem clear29 : clearsList ds29 := by unfold clearsList; decide +kernel
theorem valid29 (d : List Shift) (hd : d ∈ ds29) :
    within (run (run (Fto.Orbit.frame 2) a29) (d.map move)) 14 := by
  simp only [ds29,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq29_0]
    exact frameBound 2 v29_0 14 (by decide)
  · rw [eq29_1]
    exact frameBound 2 v29_1 14 (by decide)
theorem covered29 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a29) (w.map move)) 23 :=
  weightedList ds29 (frameBound 2 a29 13 (by decide)) (valid29) clear29 w
def a30 : List Move := ([4,8,10,3,0,10,9,6,2,6,2,3,10] : List Nat).map (Fin.ofNat 16)

def v30_0 : List Move := ([4,8,10,3,0,10,9,6,2,6,3,1,2,9] : List Nat).map (Fin.ofNat 16)
def d30_0 : List Shift := ([1,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq30_0 : run (run (Fto.Orbit.frame 2) a30) ((d30_0).map move) =
    run (Fto.Orbit.frame 2) v30_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a30) ((d30_0).map move) k =
      run (Fto.Orbit.frame 2) v30_0 k := by decide +kernel
  exact h k

def v30_1 : List Move := ([4,8,10,3,0,10,9,6,2,6,3,1,10,9] : List Nat).map (Fin.ofNat 16)
def d30_1 : List Shift := ([1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq30_1 : run (run (Fto.Orbit.frame 2) a30) ((d30_1).map move) =
    run (Fto.Orbit.frame 2) v30_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a30) ((d30_1).map move) k =
      run (Fto.Orbit.frame 2) v30_1 k := by decide +kernel
  exact h k
def ds30 : List (List Shift) := [d30_0,d30_1]
theorem clear30 : clearsList ds30 := by unfold clearsList; decide +kernel
theorem valid30 (d : List Shift) (hd : d ∈ ds30) :
    within (run (run (Fto.Orbit.frame 2) a30) (d.map move)) 14 := by
  simp only [ds30,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq30_0]
    exact frameBound 2 v30_0 14 (by decide)
  · rw [eq30_1]
    exact frameBound 2 v30_1 14 (by decide)
theorem covered30 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a30) (w.map move)) 23 :=
  weightedList ds30 (frameBound 2 a30 13 (by decide)) (valid30) clear30 w
def a31 : List Move := ([5,2,7,14,9,15,2,7,15,9,0,9,9] : List Nat).map (Fin.ofNat 16)

def v31_0 : List Move := ([5,2,7,14,9,15,2,7,15,9,1,10,13,2] : List Nat).map (Fin.ofNat 16)
def d31_0 : List Shift := ([5,4,1,6,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq31_0 : run (run (Fto.Orbit.frame 2) a31) ((d31_0).map move) =
    run (Fto.Orbit.frame 2) v31_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a31) ((d31_0).map move) k =
      run (Fto.Orbit.frame 2) v31_0 k := by decide +kernel
  exact h k

def v31_1 : List Move := ([5,2,7,14,9,15,2,7,15,9,2,13,10,0] : List Nat).map (Fin.ofNat 16)
def d31_1 : List Shift := ([0,5,4,2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq31_1 : run (run (Fto.Orbit.frame 2) a31) ((d31_1).map move) =
    run (Fto.Orbit.frame 2) v31_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a31) ((d31_1).map move) k =
      run (Fto.Orbit.frame 2) v31_1 k := by decide +kernel
  exact h k
def ds31 : List (List Shift) := [d31_0,d31_1]
theorem clear31 : clearsList ds31 := by unfold clearsList; decide +kernel
theorem valid31 (d : List Shift) (hd : d ∈ ds31) :
    within (run (run (Fto.Orbit.frame 2) a31) (d.map move)) 14 := by
  simp only [ds31,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq31_0]
    exact frameBound 2 v31_0 14 (by decide)
  · rw [eq31_1]
    exact frameBound 2 v31_1 14 (by decide)
theorem covered31 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a31) (w.map move)) 23 :=
  weightedList ds31 (frameBound 2 a31 13 (by decide)) (valid31) clear31 w
def a32 : List Move := ([8,2,7,4,10,9,13,2,1,15,11,3,10] : List Nat).map (Fin.ofNat 16)

def v32_0 : List Move := ([8,2,7,4,10,9,13,2,1,15,10,1,5,9] : List Nat).map (Fin.ofNat 16)
def d32_0 : List Shift := ([1,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq32_0 : run (run (Fto.Orbit.frame 2) a32) ((d32_0).map move) =
    run (Fto.Orbit.frame 2) v32_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a32) ((d32_0).map move) k =
      run (Fto.Orbit.frame 2) v32_0 k := by decide +kernel
  exact h k

def v32_1 : List Move := ([8,2,7,4,10,9,13,2,1,15,10,1,13,9] : List Nat).map (Fin.ofNat 16)
def d32_1 : List Shift := ([1,7,5] : List Nat).map (Fin.ofNat 8)
theorem eq32_1 : run (run (Fto.Orbit.frame 2) a32) ((d32_1).map move) =
    run (Fto.Orbit.frame 2) v32_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a32) ((d32_1).map move) k =
      run (Fto.Orbit.frame 2) v32_1 k := by decide +kernel
  exact h k
def ds32 : List (List Shift) := [d32_0,d32_1]
theorem clear32 : clearsList ds32 := by unfold clearsList; decide +kernel
theorem valid32 (d : List Shift) (hd : d ∈ ds32) :
    within (run (run (Fto.Orbit.frame 2) a32) (d.map move)) 14 := by
  simp only [ds32,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq32_0]
    exact frameBound 2 v32_0 14 (by decide)
  · rw [eq32_1]
    exact frameBound 2 v32_1 14 (by decide)
theorem covered32 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a32) (w.map move)) 23 :=
  weightedList ds32 (frameBound 2 a32 13 (by decide)) (valid32) clear32 w
def a33 : List Move := ([8,2,7,13,4,14,11,0,13,2,8,10,10] : List Nat).map (Fin.ofNat 16)

def v33_0 : List Move := ([8,2,7,13,4,14,11,0,13,2,1,8,2,5] : List Nat).map (Fin.ofNat 16)
def d33_0 : List Shift := ([0,1,4,2,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq33_0 : run (run (Fto.Orbit.frame 2) a33) ((d33_0).map move) =
    run (Fto.Orbit.frame 2) v33_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a33) ((d33_0).map move) k =
      run (Fto.Orbit.frame 2) v33_0 k := by decide +kernel
  exact h k

def v33_1 : List Move := ([8,2,7,13,4,14,11,0,13,2,9,8,2,13] : List Nat).map (Fin.ofNat 16)
def d33_1 : List Shift := ([0,6,5,2,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq33_1 : run (run (Fto.Orbit.frame 2) a33) ((d33_1).map move) =
    run (Fto.Orbit.frame 2) v33_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a33) ((d33_1).map move) k =
      run (Fto.Orbit.frame 2) v33_1 k := by decide +kernel
  exact h k
def ds33 : List (List Shift) := [d33_0,d33_1]
theorem clear33 : clearsList ds33 := by unfold clearsList; decide +kernel
theorem valid33 (d : List Shift) (hd : d ∈ ds33) :
    within (run (run (Fto.Orbit.frame 2) a33) (d.map move)) 14 := by
  simp only [ds33,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq33_0]
    exact frameBound 2 v33_0 14 (by decide)
  · rw [eq33_1]
    exact frameBound 2 v33_1 14 (by decide)
theorem covered33 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a33) (w.map move)) 23 :=
  weightedList ds33 (frameBound 2 a33 13 (by decide)) (valid33) clear33 w
def a34 : List Move := ([8,10,8,10,7,5,15,0,7,4,5,1,1] : List Nat).map (Fin.ofNat 16)

def v34_0 : List Move := ([8,10,8,10,7,5,15,0,7,4,0,2,8,5] : List Nat).map (Fin.ofNat 16)
def d34_0 : List Shift := ([4,1,0,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq34_0 : run (run (Fto.Orbit.frame 2) a34) ((d34_0).map move) =
    run (Fto.Orbit.frame 2) v34_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a34) ((d34_0).map move) k =
      run (Fto.Orbit.frame 2) v34_0 k := by decide +kernel
  exact h k

def v34_1 : List Move := ([8,10,8,10,7,5,15,0,7,4,0,5,9,2] : List Nat).map (Fin.ofNat 16)
def d34_1 : List Shift := ([1,0,5,3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq34_1 : run (run (Fto.Orbit.frame 2) a34) ((d34_1).map move) =
    run (Fto.Orbit.frame 2) v34_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a34) ((d34_1).map move) k =
      run (Fto.Orbit.frame 2) v34_1 k := by decide +kernel
  exact h k
def ds34 : List (List Shift) := [d34_0,d34_1]
theorem clear34 : clearsList ds34 := by unfold clearsList; decide +kernel
theorem valid34 (d : List Shift) (hd : d ∈ ds34) :
    within (run (run (Fto.Orbit.frame 2) a34) (d.map move)) 14 := by
  simp only [ds34,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq34_0]
    exact frameBound 2 v34_0 14 (by decide)
  · rw [eq34_1]
    exact frameBound 2 v34_1 14 (by decide)
theorem covered34 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a34) (w.map move)) 23 :=
  weightedList ds34 (frameBound 2 a34 13 (by decide)) (valid34) clear34 w
def a35 : List Move := ([8,12,5,14,15,3,0,12,15,11,13,8,8] : List Nat).map (Fin.ofNat 16)

def v35_0 : List Move := ([8,12,5,14,15,3,0,12,15,11,0,10,1,2] : List Nat).map (Fin.ofNat 16)
def d35_0 : List Shift := ([4,3,0,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq35_0 : run (run (Fto.Orbit.frame 2) a35) ((d35_0).map move) =
    run (Fto.Orbit.frame 2) v35_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a35) ((d35_0).map move) k =
      run (Fto.Orbit.frame 2) v35_0 k := by decide +kernel
  exact h k

def v35_1 : List Move := ([8,12,5,14,15,3,0,12,15,11,10,0,13,1] : List Nat).map (Fin.ofNat 16)
def d35_1 : List Shift := ([4,3,6,0,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq35_1 : run (run (Fto.Orbit.frame 2) a35) ((d35_1).map move) =
    run (Fto.Orbit.frame 2) v35_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a35) ((d35_1).map move) k =
      run (Fto.Orbit.frame 2) v35_1 k := by decide +kernel
  exact h k

def v35_2 : List Move := ([8,12,5,14,15,3,0,12,15,11,10,1,13,2] : List Nat).map (Fin.ofNat 16)
def d35_2 : List Shift := ([4,3,6,1,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq35_2 : run (run (Fto.Orbit.frame 2) a35) ((d35_2).map move) =
    run (Fto.Orbit.frame 2) v35_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a35) ((d35_2).map move) k =
      run (Fto.Orbit.frame 2) v35_2 k := by decide +kernel
  exact h k
def ds35 : List (List Shift) := [d35_0,d35_1,d35_2]
theorem clear35 : clearsList ds35 := by unfold clearsList; decide +kernel
theorem valid35 (d : List Shift) (hd : d ∈ ds35) :
    within (run (run (Fto.Orbit.frame 2) a35) (d.map move)) 14 := by
  simp only [ds35,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl
  · rw [eq35_0]
    exact frameBound 2 v35_0 14 (by decide)
  · rw [eq35_1]
    exact frameBound 2 v35_1 14 (by decide)
  · rw [eq35_2]
    exact frameBound 2 v35_2 14 (by decide)
theorem covered35 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a35) (w.map move)) 23 :=
  weightedList ds35 (frameBound 2 a35 13 (by decide)) (valid35) clear35 w
def a36 : List Move := ([10,4,2,4,14,4,5,2,7,1,5,2,2] : List Nat).map (Fin.ofNat 16)

def v36_0 : List Move := ([10,4,2,4,14,4,5,2,7,1,1,5,10,0] : List Nat).map (Fin.ofNat 16)
def d36_0 : List Shift := ([2,1,6,3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq36_0 : run (run (Fto.Orbit.frame 2) a36) ((d36_0).map move) =
    run (Fto.Orbit.frame 2) v36_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a36) ((d36_0).map move) k =
      run (Fto.Orbit.frame 2) v36_0 k := by decide +kernel
  exact h k

def v36_1 : List Move := ([10,4,2,4,14,4,5,2,7,1,1,10,0,9] : List Nat).map (Fin.ofNat 16)
def d36_1 : List Shift := ([2,7,1,6,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq36_1 : run (run (Fto.Orbit.frame 2) a36) ((d36_1).map move) =
    run (Fto.Orbit.frame 2) v36_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a36) ((d36_1).map move) k =
      run (Fto.Orbit.frame 2) v36_1 k := by decide +kernel
  exact h k
def ds36 : List (List Shift) := [d36_0,d36_1]
theorem clear36 : clearsList ds36 := by unfold clearsList; decide +kernel
theorem valid36 (d : List Shift) (hd : d ∈ ds36) :
    within (run (run (Fto.Orbit.frame 2) a36) (d.map move)) 14 := by
  simp only [ds36,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq36_0]
    exact frameBound 2 v36_0 14 (by decide)
  · rw [eq36_1]
    exact frameBound 2 v36_1 14 (by decide)
theorem covered36 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a36) (w.map move)) 23 :=
  weightedList ds36 (frameBound 2 a36 13 (by decide)) (valid36) clear36 w
def a37 : List Move := ([10,9,3,14,0,3,9,6,14,5,9,8,8] : List Nat).map (Fin.ofNat 16)

def v37_0 : List Move := ([10,9,3,14,0,3,9,6,14,5,2,9,0,5] : List Nat).map (Fin.ofNat 16)
def d37_0 : List Shift := ([4,1,2,5,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq37_0 : run (run (Fto.Orbit.frame 2) a37) ((d37_0).map move) =
    run (Fto.Orbit.frame 2) v37_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a37) ((d37_0).map move) k =
      run (Fto.Orbit.frame 2) v37_0 k := by decide +kernel
  exact h k

def v37_1 : List Move := ([10,9,3,14,0,3,9,6,14,5,10,9,0,13] : List Nat).map (Fin.ofNat 16)
def d37_1 : List Shift := ([4,1,6,5,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq37_1 : run (run (Fto.Orbit.frame 2) a37) ((d37_1).map move) =
    run (Fto.Orbit.frame 2) v37_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a37) ((d37_1).map move) k =
      run (Fto.Orbit.frame 2) v37_1 k := by decide +kernel
  exact h k
def ds37 : List (List Shift) := [d37_0,d37_1]
theorem clear37 : clearsList ds37 := by unfold clearsList; decide +kernel
theorem valid37 (d : List Shift) (hd : d ∈ ds37) :
    within (run (run (Fto.Orbit.frame 2) a37) (d.map move)) 14 := by
  simp only [ds37,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq37_0]
    exact frameBound 2 v37_0 14 (by decide)
  · rw [eq37_1]
    exact frameBound 2 v37_1 14 (by decide)
theorem covered37 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a37) (w.map move)) 23 :=
  weightedList ds37 (frameBound 2 a37 13 (by decide)) (valid37) clear37 w
def a38 : List Move := ([10,14,12,1,4,2,11,8,12,9,5,1,1] : List Nat).map (Fin.ofNat 16)

def v38_0 : List Move := ([10,14,12,1,4,2,11,8,12,9,0,2,8,5] : List Nat).map (Fin.ofNat 16)
def d38_0 : List Shift := ([4,1,0,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq38_0 : run (run (Fto.Orbit.frame 2) a38) ((d38_0).map move) =
    run (Fto.Orbit.frame 2) v38_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a38) ((d38_0).map move) k =
      run (Fto.Orbit.frame 2) v38_0 k := by decide +kernel
  exact h k

def v38_1 : List Move := ([10,14,12,1,4,2,11,8,12,9,0,9,2,8] : List Nat).map (Fin.ofNat 16)
def d38_1 : List Shift := ([1,7,0,5,2,4] : List Nat).map (Fin.ofNat 8)
theorem eq38_1 : run (run (Fto.Orbit.frame 2) a38) ((d38_1).map move) =
    run (Fto.Orbit.frame 2) v38_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a38) ((d38_1).map move) k =
      run (Fto.Orbit.frame 2) v38_1 k := by decide +kernel
  exact h k

def v38_2 : List Move := ([10,14,12,1,4,2,11,8,12,9,2,8,5,10] : List Nat).map (Fin.ofNat 16)
def d38_2 : List Shift := ([1,7,2,4,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq38_2 : run (run (Fto.Orbit.frame 2) a38) ((d38_2).map move) =
    run (Fto.Orbit.frame 2) v38_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a38) ((d38_2).map move) k =
      run (Fto.Orbit.frame 2) v38_2 k := by decide +kernel
  exact h k

def v38_3 : List Move := ([10,14,12,1,4,2,11,8,12,9,2,9,5,8] : List Nat).map (Fin.ofNat 16)
def d38_3 : List Shift := ([1,7,2,5,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq38_3 : run (run (Fto.Orbit.frame 2) a38) ((d38_3).map move) =
    run (Fto.Orbit.frame 2) v38_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a38) ((d38_3).map move) k =
      run (Fto.Orbit.frame 2) v38_3 k := by decide +kernel
  exact h k

def v38_4 : List Move := ([10,14,12,1,4,2,11,8,12,9,9,2,8,10] : List Nat).map (Fin.ofNat 16)
def d38_4 : List Shift := ([1,7,5,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq38_4 : run (run (Fto.Orbit.frame 2) a38) ((d38_4).map move) =
    run (Fto.Orbit.frame 2) v38_4 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a38) ((d38_4).map move) k =
      run (Fto.Orbit.frame 2) v38_4 k := by decide +kernel
  exact h k
def ds38 : List (List Shift) := [d38_0,d38_1,d38_2,d38_3,d38_4]
theorem clear38 : clearsList ds38 := by unfold clearsList; decide +kernel
theorem valid38 (d : List Shift) (hd : d ∈ ds38) :
    within (run (run (Fto.Orbit.frame 2) a38) (d.map move)) 14 := by
  simp only [ds38,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl | rfl
  · rw [eq38_0]
    exact frameBound 2 v38_0 14 (by decide)
  · rw [eq38_1]
    exact frameBound 2 v38_1 14 (by decide)
  · rw [eq38_2]
    exact frameBound 2 v38_2 14 (by decide)
  · rw [eq38_3]
    exact frameBound 2 v38_3 14 (by decide)
  · rw [eq38_4]
    exact frameBound 2 v38_4 14 (by decide)
theorem covered38 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a38) (w.map move)) 23 :=
  weightedList ds38 (frameBound 2 a38 13 (by decide)) (valid38) clear38 w
def a39 : List Move := ([14,15,2,15,5,2,14,0,10,14,13,8,8] : List Nat).map (Fin.ofNat 16)

def v39_0 : List Move := ([14,15,2,15,5,2,14,0,10,14,0,10,1,2] : List Nat).map (Fin.ofNat 16)
def d39_0 : List Shift := ([4,3,0,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq39_0 : run (run (Fto.Orbit.frame 2) a39) ((d39_0).map move) =
    run (Fto.Orbit.frame 2) v39_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a39) ((d39_0).map move) k =
      run (Fto.Orbit.frame 2) v39_0 k := by decide +kernel
  exact h k

def v39_1 : List Move := ([14,15,2,15,5,2,14,0,10,14,1,13,0,2] : List Nat).map (Fin.ofNat 16)
def d39_1 : List Shift := ([4,3,1,7,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq39_1 : run (run (Fto.Orbit.frame 2) a39) ((d39_1).map move) =
    run (Fto.Orbit.frame 2) v39_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a39) ((d39_1).map move) k =
      run (Fto.Orbit.frame 2) v39_1 k := by decide +kernel
  exact h k

def v39_2 : List Move := ([14,15,2,15,5,2,14,0,10,14,9,0,10,1] : List Nat).map (Fin.ofNat 16)
def d39_2 : List Shift := ([4,3,5,0,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq39_2 : run (run (Fto.Orbit.frame 2) a39) ((d39_2).map move) =
    run (Fto.Orbit.frame 2) v39_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a39) ((d39_2).map move) k =
      run (Fto.Orbit.frame 2) v39_2 k := by decide +kernel
  exact h k

def v39_3 : List Move := ([14,15,2,15,5,2,14,0,10,14,9,13,0,10] : List Nat).map (Fin.ofNat 16)
def d39_3 : List Shift := ([4,5,0,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq39_3 : run (run (Fto.Orbit.frame 2) a39) ((d39_3).map move) =
    run (Fto.Orbit.frame 2) v39_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a39) ((d39_3).map move) k =
      run (Fto.Orbit.frame 2) v39_3 k := by decide +kernel
  exact h k
def ds39 : List (List Shift) := [d39_0,d39_1,d39_2,d39_3]
theorem clear39 : clearsList ds39 := by unfold clearsList; decide +kernel
theorem valid39 (d : List Shift) (hd : d ∈ ds39) :
    within (run (run (Fto.Orbit.frame 2) a39) (d.map move)) 14 := by
  simp only [ds39,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq39_0]
    exact frameBound 2 v39_0 14 (by decide)
  · rw [eq39_1]
    exact frameBound 2 v39_1 14 (by decide)
  · rw [eq39_2]
    exact frameBound 2 v39_2 14 (by decide)
  · rw [eq39_3]
    exact frameBound 2 v39_3 14 (by decide)
theorem covered39 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a39) (w.map move)) 23 :=
  weightedList ds39 (frameBound 2 a39 13 (by decide)) (valid39) clear39 w
def a40 : List Move := ([15,12,8,4,2,8,4,10,12,15,13,10,10] : List Nat).map (Fin.ofNat 16)

def v40_0 : List Move := ([15,12,8,4,2,8,4,10,12,15,0,13,2,1] : List Nat).map (Fin.ofNat 16)
def d40_0 : List Shift := ([6,3,0,7,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq40_0 : run (run (Fto.Orbit.frame 2) a40) ((d40_0).map move) =
    run (Fto.Orbit.frame 2) v40_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a40) ((d40_0).map move) k =
      run (Fto.Orbit.frame 2) v40_0 k := by decide +kernel
  exact h k

def v40_1 : List Move := ([15,12,8,4,2,8,4,10,12,15,2,9,0,1] : List Nat).map (Fin.ofNat 16)
def d40_1 : List Shift := ([6,3,2,5,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq40_1 : run (run (Fto.Orbit.frame 2) a40) ((d40_1).map move) =
    run (Fto.Orbit.frame 2) v40_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a40) ((d40_1).map move) k =
      run (Fto.Orbit.frame 2) v40_1 k := by decide +kernel
  exact h k
def ds40 : List (List Shift) := [d40_0,d40_1]
theorem clear40 : clearsList ds40 := by unfold clearsList; decide +kernel
theorem valid40 (d : List Shift) (hd : d ∈ ds40) :
    within (run (run (Fto.Orbit.frame 2) a40) (d.map move)) 14 := by
  simp only [ds40,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq40_0]
    exact frameBound 2 v40_0 14 (by decide)
  · rw [eq40_1]
    exact frameBound 2 v40_1 14 (by decide)
theorem covered40 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a40) (w.map move)) 23 :=
  weightedList ds40 (frameBound 2 a40 13 (by decide)) (valid40) clear40 w
def a41 : List Move := ([0,6,9,0,13,14,15,0,12,2,8,9,9] : List Nat).map (Fin.ofNat 16)

def v41_0 : List Move := ([0,6,9,0,13,14,15,0,12,2,1,10,5,2] : List Nat).map (Fin.ofNat 16)
def d41_0 : List Shift := ([0,1,6,3,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq41_0 : run (run (Fto.Orbit.frame 3) a41) ((d41_0).map move) =
    run (Fto.Orbit.frame 3) v41_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a41) ((d41_0).map move) k =
      run (Fto.Orbit.frame 3) v41_0 k := by decide +kernel
  exact h k

def v41_1 : List Move := ([0,6,9,0,13,14,15,0,12,2,10,1,8,5] : List Nat).map (Fin.ofNat 16)
def d41_1 : List Shift := ([5,0,6,1,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq41_1 : run (run (Fto.Orbit.frame 3) a41) ((d41_1).map move) =
    run (Fto.Orbit.frame 3) v41_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a41) ((d41_1).map move) k =
      run (Fto.Orbit.frame 3) v41_1 k := by decide +kernel
  exact h k

def v41_2 : List Move := ([0,6,9,0,13,14,15,0,12,2,10,5,8,2] : List Nat).map (Fin.ofNat 16)
def d41_2 : List Shift := ([5,0,6,3,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq41_2 : run (run (Fto.Orbit.frame 3) a41) ((d41_2).map move) =
    run (Fto.Orbit.frame 3) v41_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a41) ((d41_2).map move) k =
      run (Fto.Orbit.frame 3) v41_2 k := by decide +kernel
  exact h k

def v41_3 : List Move := ([0,6,9,0,13,14,15,0,12,2,13,1,10,5] : List Nat).map (Fin.ofNat 16)
def d41_3 : List Shift := ([5,0,7,1,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq41_3 : run (run (Fto.Orbit.frame 3) a41) ((d41_3).map move) =
    run (Fto.Orbit.frame 3) v41_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a41) ((d41_3).map move) k =
      run (Fto.Orbit.frame 3) v41_3 k := by decide +kernel
  exact h k

def v41_4 : List Move := ([0,6,9,0,13,14,15,0,12,2,13,10,5,8] : List Nat).map (Fin.ofNat 16)
def d41_4 : List Shift := ([5,0,7,6,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq41_4 : run (run (Fto.Orbit.frame 3) a41) ((d41_4).map move) =
    run (Fto.Orbit.frame 3) v41_4 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a41) ((d41_4).map move) k =
      run (Fto.Orbit.frame 3) v41_4 k := by decide +kernel
  exact h k
def ds41 : List (List Shift) := [d41_0,d41_1,d41_2,d41_3,d41_4]
theorem clear41 : clearsList ds41 := by unfold clearsList; decide +kernel
theorem valid41 (d : List Shift) (hd : d ∈ ds41) :
    within (run (run (Fto.Orbit.frame 3) a41) (d.map move)) 14 := by
  simp only [ds41,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl | rfl
  · rw [eq41_0]
    exact frameBound 3 v41_0 14 (by decide)
  · rw [eq41_1]
    exact frameBound 3 v41_1 14 (by decide)
  · rw [eq41_2]
    exact frameBound 3 v41_2 14 (by decide)
  · rw [eq41_3]
    exact frameBound 3 v41_3 14 (by decide)
  · rw [eq41_4]
    exact frameBound 3 v41_4 14 (by decide)
theorem covered41 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 3) a41) (w.map move)) 23 :=
  weightedList ds41 (frameBound 3 a41 13 (by decide)) (valid41) clear41 w
def a42 : List Move := ([12,6,0,5,14,10,1,12,6,10,6,14,9] : List Nat).map (Fin.ofNat 16)

def v42_0 : List Move := ([12,6,0,5,14,10,1,12,6,10,9,5,2,13] : List Nat).map (Fin.ofNat 16)
def d42_0 : List Shift := ([3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq42_0 : run (run (Fto.Orbit.frame 3) a42) ((d42_0).map move) =
    run (Fto.Orbit.frame 3) v42_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a42) ((d42_0).map move) k =
      run (Fto.Orbit.frame 3) v42_0 k := by decide +kernel
  exact h k

def v42_1 : List Move := ([12,6,0,5,14,10,1,12,6,10,9,5,10,13] : List Nat).map (Fin.ofNat 16)
def d42_1 : List Shift := ([3,6,7] : List Nat).map (Fin.ofNat 8)
theorem eq42_1 : run (run (Fto.Orbit.frame 3) a42) ((d42_1).map move) =
    run (Fto.Orbit.frame 3) v42_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a42) ((d42_1).map move) k =
      run (Fto.Orbit.frame 3) v42_1 k := by decide +kernel
  exact h k
def ds42 : List (List Shift) := [d42_0,d42_1]
theorem clear42 : clearsList ds42 := by unfold clearsList; decide +kernel
theorem valid42 (d : List Shift) (hd : d ∈ ds42) :
    within (run (run (Fto.Orbit.frame 3) a42) (d.map move)) 14 := by
  simp only [ds42,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq42_0]
    exact frameBound 3 v42_0 14 (by decide)
  · rw [eq42_1]
    exact frameBound 3 v42_1 14 (by decide)
theorem covered42 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 3) a42) (w.map move)) 23 :=
  weightedList ds42 (frameBound 3 a42 13 (by decide)) (valid42) clear42 w
def a43 : List Move := ([1,6,2,13,4,6,11,6,13,0,2,5,5] : List Nat).map (Fin.ofNat 16)

def v43_0 : List Move := ([1,6,2,13,4,6,11,6,13,0,0,13,1,8] : List Nat).map (Fin.ofNat 16)
def d43_0 : List Shift := ([3,6,0,7,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq43_0 : run (run (Fto.Orbit.frame 4) a43) ((d43_0).map move) =
    run (Fto.Orbit.frame 4) v43_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a43) ((d43_0).map move) k =
      run (Fto.Orbit.frame 4) v43_0 k := by decide +kernel
  exact h k

def v43_1 : List Move := ([1,6,2,13,4,6,11,6,13,0,13,1,8,9] : List Nat).map (Fin.ofNat 16)
def d43_1 : List Shift := ([6,1,7,4,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq43_1 : run (run (Fto.Orbit.frame 4) a43) ((d43_1).map move) =
    run (Fto.Orbit.frame 4) v43_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a43) ((d43_1).map move) k =
      run (Fto.Orbit.frame 4) v43_1 k := by decide +kernel
  exact h k
def ds43 : List (List Shift) := [d43_0,d43_1]
theorem clear43 : clearsList ds43 := by unfold clearsList; decide +kernel
theorem valid43 (d : List Shift) (hd : d ∈ ds43) :
    within (run (run (Fto.Orbit.frame 4) a43) (d.map move)) 14 := by
  simp only [ds43,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq43_0]
    exact frameBound 4 v43_0 14 (by decide)
  · rw [eq43_1]
    exact frameBound 4 v43_1 14 (by decide)
theorem covered43 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a43) (w.map move)) 23 :=
  weightedList ds43 (frameBound 4 a43 13 (by decide)) (valid43) clear43 w
def a44 : List Move := ([1,6,5,6,12,11,6,2,3,15,5,1,1] : List Nat).map (Fin.ofNat 16)

def v44_0 : List Move := ([1,6,5,6,12,11,6,2,3,15,0,5,9,2] : List Nat).map (Fin.ofNat 16)
def d44_0 : List Shift := ([1,0,5,3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq44_0 : run (run (Fto.Orbit.frame 4) a44) ((d44_0).map move) =
    run (Fto.Orbit.frame 4) v44_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a44) ((d44_0).map move) k =
      run (Fto.Orbit.frame 4) v44_0 k := by decide +kernel
  exact h k

def v44_1 : List Move := ([1,6,5,6,12,11,6,2,3,15,0,9,2,8] : List Nat).map (Fin.ofNat 16)
def d44_1 : List Shift := ([1,7,0,5,2,4] : List Nat).map (Fin.ofNat 8)
theorem eq44_1 : run (run (Fto.Orbit.frame 4) a44) ((d44_1).map move) =
    run (Fto.Orbit.frame 4) v44_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a44) ((d44_1).map move) k =
      run (Fto.Orbit.frame 4) v44_1 k := by decide +kernel
  exact h k

def v44_2 : List Move := ([1,6,5,6,12,11,6,2,3,15,8,5,9,10] : List Nat).map (Fin.ofNat 16)
def d44_2 : List Shift := ([1,7,4,3,5,6] : List Nat).map (Fin.ofNat 8)
theorem eq44_2 : run (run (Fto.Orbit.frame 4) a44) ((d44_2).map move) =
    run (Fto.Orbit.frame 4) v44_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a44) ((d44_2).map move) k =
      run (Fto.Orbit.frame 4) v44_2 k := by decide +kernel
  exact h k

def v44_3 : List Move := ([1,6,5,6,12,11,6,2,3,15,9,2,8,10] : List Nat).map (Fin.ofNat 16)
def d44_3 : List Shift := ([1,7,5,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq44_3 : run (run (Fto.Orbit.frame 4) a44) ((d44_3).map move) =
    run (Fto.Orbit.frame 4) v44_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a44) ((d44_3).map move) k =
      run (Fto.Orbit.frame 4) v44_3 k := by decide +kernel
  exact h k
def ds44 : List (List Shift) := [d44_0,d44_1,d44_2,d44_3]
theorem clear44 : clearsList ds44 := by unfold clearsList; decide +kernel
theorem valid44 (d : List Shift) (hd : d ∈ ds44) :
    within (run (run (Fto.Orbit.frame 4) a44) (d.map move)) 14 := by
  simp only [ds44,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq44_0]
    exact frameBound 4 v44_0 14 (by decide)
  · rw [eq44_1]
    exact frameBound 4 v44_1 14 (by decide)
  · rw [eq44_2]
    exact frameBound 4 v44_2 14 (by decide)
  · rw [eq44_3]
    exact frameBound 4 v44_3 14 (by decide)
theorem covered44 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a44) (w.map move)) 23 :=
  weightedList ds44 (frameBound 4 a44 13 (by decide)) (valid44) clear44 w
def a45 : List Move := ([1,12,2,6,5,14,15,0,13,8,13,1,1] : List Nat).map (Fin.ofNat 16)

def v45_0 : List Move := ([1,12,2,6,5,14,15,0,13,8,9,2,0,10] : List Nat).map (Fin.ofNat 16)
def d45_0 : List Shift := ([1,6,3,2,5,0] : List Nat).map (Fin.ofNat 8)
theorem eq45_0 : run (run (Fto.Orbit.frame 4) a45) ((d45_0).map move) =
    run (Fto.Orbit.frame 4) v45_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a45) ((d45_0).map move) k =
      run (Fto.Orbit.frame 4) v45_0 k := by decide +kernel
  exact h k

def v45_1 : List Move := ([1,12,2,6,5,14,15,0,13,8,10,0,2,13] : List Nat).map (Fin.ofNat 16)
def d45_1 : List Shift := ([1,6,3,0,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq45_1 : run (run (Fto.Orbit.frame 4) a45) ((d45_1).map move) =
    run (Fto.Orbit.frame 4) v45_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a45) ((d45_1).map move) k =
      run (Fto.Orbit.frame 4) v45_1 k := by decide +kernel
  exact h k
def ds45 : List (List Shift) := [d45_0,d45_1]
theorem clear45 : clearsList ds45 := by unfold clearsList; decide +kernel
theorem valid45 (d : List Shift) (hd : d ∈ ds45) :
    within (run (run (Fto.Orbit.frame 4) a45) (d.map move)) 14 := by
  simp only [ds45,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq45_0]
    exact frameBound 4 v45_0 14 (by decide)
  · rw [eq45_1]
    exact frameBound 4 v45_1 14 (by decide)
theorem covered45 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a45) (w.map move)) 23 :=
  weightedList ds45 (frameBound 4 a45 13 (by decide)) (valid45) clear45 w
def a46 : List Move := ([2,1,8,10,12,2,9,15,0,11,1,10,10] : List Nat).map (Fin.ofNat 16)

def v46_0 : List Move := ([2,1,8,10,12,2,9,15,0,11,0,13,8,1] : List Nat).map (Fin.ofNat 16)
def d46_0 : List Shift := ([1,6,5,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq46_0 : run (run (Fto.Orbit.frame 4) a46) ((d46_0).map move) =
    run (Fto.Orbit.frame 4) v46_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a46) ((d46_0).map move) k =
      run (Fto.Orbit.frame 4) v46_0 k := by decide +kernel
  exact h k

def v46_1 : List Move := ([2,1,8,10,12,2,9,15,0,11,2,8,13,0] : List Nat).map (Fin.ofNat 16)
def d46_1 : List Shift := ([0,6,5,2,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq46_1 : run (run (Fto.Orbit.frame 4) a46) ((d46_1).map move) =
    run (Fto.Orbit.frame 4) v46_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a46) ((d46_1).map move) k =
      run (Fto.Orbit.frame 4) v46_1 k := by decide +kernel
  exact h k
def ds46 : List (List Shift) := [d46_0,d46_1]
theorem clear46 : clearsList ds46 := by unfold clearsList; decide +kernel
theorem valid46 (d : List Shift) (hd : d ∈ ds46) :
    within (run (run (Fto.Orbit.frame 4) a46) (d.map move)) 14 := by
  simp only [ds46,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq46_0]
    exact frameBound 4 v46_0 14 (by decide)
  · rw [eq46_1]
    exact frameBound 4 v46_1 14 (by decide)
theorem covered46 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a46) (w.map move)) 23 :=
  weightedList ds46 (frameBound 4 a46 13 (by decide)) (valid46) clear46 w
def a47 : List Move := ([2,1,11,6,15,5,6,15,3,14,10,8,8] : List Nat).map (Fin.ofNat 16)

def v47_0 : List Move := ([2,1,11,6,15,5,6,15,3,14,5,10,0,1] : List Nat).map (Fin.ofNat 16)
def d47_0 : List Shift := ([4,2,3,6,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq47_0 : run (run (Fto.Orbit.frame 4) a47) ((d47_0).map move) =
    run (Fto.Orbit.frame 4) v47_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a47) ((d47_0).map move) k =
      run (Fto.Orbit.frame 4) v47_0 k := by decide +kernel
  exact h k

def v47_1 : List Move := ([2,1,11,6,15,5,6,15,3,14,13,10,0,9] : List Nat).map (Fin.ofNat 16)
def d47_1 : List Shift := ([4,2,7,6,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq47_1 : run (run (Fto.Orbit.frame 4) a47) ((d47_1).map move) =
    run (Fto.Orbit.frame 4) v47_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a47) ((d47_1).map move) k =
      run (Fto.Orbit.frame 4) v47_1 k := by decide +kernel
  exact h k
def ds47 : List (List Shift) := [d47_0,d47_1]
theorem clear47 : clearsList ds47 := by unfold clearsList; decide +kernel
theorem valid47 (d : List Shift) (hd : d ∈ ds47) :
    within (run (run (Fto.Orbit.frame 4) a47) (d.map move)) 14 := by
  simp only [ds47,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq47_0]
    exact frameBound 4 v47_0 14 (by decide)
  · rw [eq47_1]
    exact frameBound 4 v47_1 14 (by decide)
theorem covered47 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a47) (w.map move)) 23 :=
  weightedList ds47 (frameBound 4 a47 13 (by decide)) (valid47) clear47 w
def a48 : List Move := ([2,13,11,1,15,6,15,10,15,6,2,5,5] : List Nat).map (Fin.ofNat 16)

def v48_0 : List Move := ([2,13,11,1,15,6,15,10,15,6,0,1,8,2] : List Nat).map (Fin.ofNat 16)
def d48_0 : List Shift := ([4,3,0,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq48_0 : run (run (Fto.Orbit.frame 4) a48) ((d48_0).map move) =
    run (Fto.Orbit.frame 4) v48_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a48) ((d48_0).map move) k =
      run (Fto.Orbit.frame 4) v48_0 k := by decide +kernel
  exact h k

def v48_1 : List Move := ([2,13,11,1,15,6,15,10,15,6,1,8,2,9] : List Nat).map (Fin.ofNat 16)
def d48_1 : List Shift := ([3,6,1,4,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq48_1 : run (run (Fto.Orbit.frame 4) a48) ((d48_1).map move) =
    run (Fto.Orbit.frame 4) v48_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a48) ((d48_1).map move) k =
      run (Fto.Orbit.frame 4) v48_1 k := by decide +kernel
  exact h k
def ds48 : List (List Shift) := [d48_0,d48_1]
theorem clear48 : clearsList ds48 := by unfold clearsList; decide +kernel
theorem valid48 (d : List Shift) (hd : d ∈ ds48) :
    within (run (run (Fto.Orbit.frame 4) a48) (d.map move)) 14 := by
  simp only [ds48,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq48_0]
    exact frameBound 4 v48_0 14 (by decide)
  · rw [eq48_1]
    exact frameBound 4 v48_1 14 (by decide)
theorem covered48 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a48) (w.map move)) 23 :=
  weightedList ds48 (frameBound 4 a48 13 (by decide)) (valid48) clear48 w
def a49 : List Move := ([3,14,15,9,10,1,7,6,3,1,2,11,10] : List Nat).map (Fin.ofNat 16)

def v49_0 : List Move := ([3,14,15,9,10,1,7,6,3,1,11,5,1,13] : List Nat).map (Fin.ofNat 16)
def d49_0 : List Shift := ([3,1,7] : List Nat).map (Fin.ofNat 8)
theorem eq49_0 : run (run (Fto.Orbit.frame 4) a49) ((d49_0).map move) =
    run (Fto.Orbit.frame 4) v49_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a49) ((d49_0).map move) k =
      run (Fto.Orbit.frame 4) v49_0 k := by decide +kernel
  exact h k

def v49_1 : List Move := ([3,14,15,9,10,1,7,6,3,1,11,5,9,13] : List Nat).map (Fin.ofNat 16)
def d49_1 : List Shift := ([3,5,7] : List Nat).map (Fin.ofNat 8)
theorem eq49_1 : run (run (Fto.Orbit.frame 4) a49) ((d49_1).map move) =
    run (Fto.Orbit.frame 4) v49_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a49) ((d49_1).map move) k =
      run (Fto.Orbit.frame 4) v49_1 k := by decide +kernel
  exact h k
def ds49 : List (List Shift) := [d49_0,d49_1]
theorem clear49 : clearsList ds49 := by unfold clearsList; decide +kernel
theorem valid49 (d : List Shift) (hd : d ∈ ds49) :
    within (run (run (Fto.Orbit.frame 4) a49) (d.map move)) 14 := by
  simp only [ds49,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq49_0]
    exact frameBound 4 v49_0 14 (by decide)
  · rw [eq49_1]
    exact frameBound 4 v49_1 14 (by decide)
theorem covered49 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a49) (w.map move)) 23 :=
  weightedList ds49 (frameBound 4 a49 13 (by decide)) (valid49) clear49 w
def a50 : List Move := ([5,3,2,6,15,2,6,2,3,7,2,1,1] : List Nat).map (Fin.ofNat 16)

def v50_0 : List Move := ([5,3,2,6,15,2,6,2,3,7,5,9,0,13] : List Nat).map (Fin.ofNat 16)
def d50_0 : List Shift := ([1,6,3,5,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq50_0 : run (run (Fto.Orbit.frame 4) a50) ((d50_0).map move) =
    run (Fto.Orbit.frame 4) v50_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a50) ((d50_0).map move) k =
      run (Fto.Orbit.frame 4) v50_0 k := by decide +kernel
  exact h k

def v50_1 : List Move := ([5,3,2,6,15,2,6,2,3,7,9,0,13,8] : List Nat).map (Fin.ofNat 16)
def d50_1 : List Shift := ([1,6,5,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq50_1 : run (run (Fto.Orbit.frame 4) a50) ((d50_1).map move) =
    run (Fto.Orbit.frame 4) v50_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a50) ((d50_1).map move) k =
      run (Fto.Orbit.frame 4) v50_1 k := by decide +kernel
  exact h k
def ds50 : List (List Shift) := [d50_0,d50_1]
theorem clear50 : clearsList ds50 := by unfold clearsList; decide +kernel
theorem valid50 (d : List Shift) (hd : d ∈ ds50) :
    within (run (run (Fto.Orbit.frame 4) a50) (d.map move)) 14 := by
  simp only [ds50,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq50_0]
    exact frameBound 4 v50_0 14 (by decide)
  · rw [eq50_1]
    exact frameBound 4 v50_1 14 (by decide)
theorem covered50 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a50) (w.map move)) 23 :=
  weightedList ds50 (frameBound 4 a50 13 (by decide)) (valid50) clear50 w
def a51 : List Move := ([6,3,5,3,9,8,3,12,9,7,13,9,9] : List Nat).map (Fin.ofNat 16)

def v51_0 : List Move := ([6,3,5,3,9,8,3,12,9,7,2,13,1,0] : List Nat).map (Fin.ofNat 16)
def d51_0 : List Shift := ([5,3,2,7,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq51_0 : run (run (Fto.Orbit.frame 4) a51) ((d51_0).map move) =
    run (Fto.Orbit.frame 4) v51_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a51) ((d51_0).map move) k =
      run (Fto.Orbit.frame 4) v51_0 k := by decide +kernel
  exact h k

def v51_1 : List Move := ([6,3,5,3,9,8,3,12,9,7,8,2,13,0] : List Nat).map (Fin.ofNat 16)
def d51_1 : List Shift := ([5,3,4,2,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq51_1 : run (run (Fto.Orbit.frame 4) a51) ((d51_1).map move) =
    run (Fto.Orbit.frame 4) v51_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a51) ((d51_1).map move) k =
      run (Fto.Orbit.frame 4) v51_1 k := by decide +kernel
  exact h k
def ds51 : List (List Shift) := [d51_0,d51_1]
theorem clear51 : clearsList ds51 := by unfold clearsList; decide +kernel
theorem valid51 (d : List Shift) (hd : d ∈ ds51) :
    within (run (run (Fto.Orbit.frame 4) a51) (d.map move)) 14 := by
  simp only [ds51,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq51_0]
    exact frameBound 4 v51_0 14 (by decide)
  · rw [eq51_1]
    exact frameBound 4 v51_1 14 (by decide)
theorem covered51 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a51) (w.map move)) 23 :=
  weightedList ds51 (frameBound 4 a51 13 (by decide)) (valid51) clear51 w
def a52 : List Move := ([6,7,9,5,15,10,5,1,4,14,12,4,5] : List Nat).map (Fin.ofNat 16)

def v52_0 : List Move := ([6,7,9,5,15,10,5,1,4,14,1,2,9,5] : List Nat).map (Fin.ofNat 16)
def d52_0 : List Shift := ([7,1,2,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq52_0 : run (run (Fto.Orbit.frame 4) a52) ((d52_0).map move) =
    run (Fto.Orbit.frame 4) v52_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a52) ((d52_0).map move) k =
      run (Fto.Orbit.frame 4) v52_0 k := by decide +kernel
  exact h k

def v52_1 : List Move := ([6,7,9,5,15,10,5,1,4,14,1,10,9,5] : List Nat).map (Fin.ofNat 16)
def d52_1 : List Shift := ([7,1,6,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq52_1 : run (run (Fto.Orbit.frame 4) a52) ((d52_1).map move) =
    run (Fto.Orbit.frame 4) v52_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a52) ((d52_1).map move) k =
      run (Fto.Orbit.frame 4) v52_1 k := by decide +kernel
  exact h k

def v52_2 : List Move := ([6,7,9,5,15,10,5,1,4,14,5,9,0,1] : List Nat).map (Fin.ofNat 16)
def d52_2 : List Shift := ([5,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq52_2 : run (run (Fto.Orbit.frame 4) a52) ((d52_2).map move) =
    run (Fto.Orbit.frame 4) v52_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a52) ((d52_2).map move) k =
      run (Fto.Orbit.frame 4) v52_2 k := by decide +kernel
  exact h k

def v52_3 : List Move := ([6,7,9,5,15,10,5,1,4,14,5,9,8,1] : List Nat).map (Fin.ofNat 16)
def d52_3 : List Shift := ([5,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq52_3 : run (run (Fto.Orbit.frame 4) a52) ((d52_3).map move) =
    run (Fto.Orbit.frame 4) v52_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a52) ((d52_3).map move) k =
      run (Fto.Orbit.frame 4) v52_3 k := by decide +kernel
  exact h k
def ds52 : List (List Shift) := [d52_0,d52_1,d52_2,d52_3]
theorem clear52 : clearsList ds52 := by unfold clearsList; decide +kernel
theorem valid52 (d : List Shift) (hd : d ∈ ds52) :
    within (run (run (Fto.Orbit.frame 4) a52) (d.map move)) 14 := by
  simp only [ds52,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq52_0]
    exact frameBound 4 v52_0 14 (by decide)
  · rw [eq52_1]
    exact frameBound 4 v52_1 14 (by decide)
  · rw [eq52_2]
    exact frameBound 4 v52_2 14 (by decide)
  · rw [eq52_3]
    exact frameBound 4 v52_3 14 (by decide)
theorem covered52 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a52) (w.map move)) 23 :=
  weightedList ds52 (frameBound 4 a52 13 (by decide)) (valid52) clear52 w
def a53 : List Move := ([7,1,3,13,14,5,15,11,12,2,5,1,1] : List Nat).map (Fin.ofNat 16)

def v53_0 : List Move := ([7,1,3,13,14,5,15,11,12,2,0,2,8,5] : List Nat).map (Fin.ofNat 16)
def d53_0 : List Shift := ([4,1,0,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq53_0 : run (run (Fto.Orbit.frame 4) a53) ((d53_0).map move) =
    run (Fto.Orbit.frame 4) v53_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a53) ((d53_0).map move) k =
      run (Fto.Orbit.frame 4) v53_0 k := by decide +kernel
  exact h k

def v53_1 : List Move := ([7,1,3,13,14,5,15,11,12,2,0,5,9,2] : List Nat).map (Fin.ofNat 16)
def d53_1 : List Shift := ([1,0,5,3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq53_1 : run (run (Fto.Orbit.frame 4) a53) ((d53_1).map move) =
    run (Fto.Orbit.frame 4) v53_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a53) ((d53_1).map move) k =
      run (Fto.Orbit.frame 4) v53_1 k := by decide +kernel
  exact h k
def ds53 : List (List Shift) := [d53_0,d53_1]
theorem clear53 : clearsList ds53 := by unfold clearsList; decide +kernel
theorem valid53 (d : List Shift) (hd : d ∈ ds53) :
    within (run (run (Fto.Orbit.frame 4) a53) (d.map move)) 14 := by
  simp only [ds53,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq53_0]
    exact frameBound 4 v53_0 14 (by decide)
  · rw [eq53_1]
    exact frameBound 4 v53_1 14 (by decide)
theorem covered53 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a53) (w.map move)) 23 :=
  weightedList ds53 (frameBound 4 a53 13 (by decide)) (valid53) clear53 w
def a54 : List Move := ([9,11,1,2,6,5,11,12,7,4,13,8,8] : List Nat).map (Fin.ofNat 16)

def v54_0 : List Move := ([9,11,1,2,6,5,11,12,7,4,0,10,1,2] : List Nat).map (Fin.ofNat 16)
def d54_0 : List Shift := ([4,3,0,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq54_0 : run (run (Fto.Orbit.frame 4) a54) ((d54_0).map move) =
    run (Fto.Orbit.frame 4) v54_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a54) ((d54_0).map move) k =
      run (Fto.Orbit.frame 4) v54_0 k := by decide +kernel
  exact h k

def v54_1 : List Move := ([9,11,1,2,6,5,11,12,7,4,1,13,0,2] : List Nat).map (Fin.ofNat 16)
def d54_1 : List Shift := ([4,3,1,7,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq54_1 : run (run (Fto.Orbit.frame 4) a54) ((d54_1).map move) =
    run (Fto.Orbit.frame 4) v54_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a54) ((d54_1).map move) k =
      run (Fto.Orbit.frame 4) v54_1 k := by decide +kernel
  exact h k

def v54_2 : List Move := ([9,11,1,2,6,5,11,12,7,4,9,0,10,1] : List Nat).map (Fin.ofNat 16)
def d54_2 : List Shift := ([4,3,5,0,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq54_2 : run (run (Fto.Orbit.frame 4) a54) ((d54_2).map move) =
    run (Fto.Orbit.frame 4) v54_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a54) ((d54_2).map move) k =
      run (Fto.Orbit.frame 4) v54_2 k := by decide +kernel
  exact h k

def v54_3 : List Move := ([9,11,1,2,6,5,11,12,7,4,9,13,0,10] : List Nat).map (Fin.ofNat 16)
def d54_3 : List Shift := ([4,5,0,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq54_3 : run (run (Fto.Orbit.frame 4) a54) ((d54_3).map move) =
    run (Fto.Orbit.frame 4) v54_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a54) ((d54_3).map move) k =
      run (Fto.Orbit.frame 4) v54_3 k := by decide +kernel
  exact h k
def ds54 : List (List Shift) := [d54_0,d54_1,d54_2,d54_3]
theorem clear54 : clearsList ds54 := by unfold clearsList; decide +kernel
theorem valid54 (d : List Shift) (hd : d ∈ ds54) :
    within (run (run (Fto.Orbit.frame 4) a54) (d.map move)) 14 := by
  simp only [ds54,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq54_0]
    exact frameBound 4 v54_0 14 (by decide)
  · rw [eq54_1]
    exact frameBound 4 v54_1 14 (by decide)
  · rw [eq54_2]
    exact frameBound 4 v54_2 14 (by decide)
  · rw [eq54_3]
    exact frameBound 4 v54_3 14 (by decide)
theorem covered54 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a54) (w.map move)) 23 :=
  weightedList ds54 (frameBound 4 a54 13 (by decide)) (valid54) clear54 w
def a55 : List Move := ([10,5,11,6,10,12,3,4,13,11,1,0,0] : List Nat).map (Fin.ofNat 16)

def v55_0 : List Move := ([10,5,11,6,10,12,3,4,13,11,5,8,2,13] : List Nat).map (Fin.ofNat 16)
def d55_0 : List Shift := ([0,5,3,4,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq55_0 : run (run (Fto.Orbit.frame 4) a55) ((d55_0).map move) =
    run (Fto.Orbit.frame 4) v55_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a55) ((d55_0).map move) k =
      run (Fto.Orbit.frame 4) v55_0 k := by decide +kernel
  exact h k

def v55_1 : List Move := ([10,5,11,6,10,12,3,4,13,11,8,2,13,10] : List Nat).map (Fin.ofNat 16)
def d55_1 : List Shift := ([0,5,4,2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq55_1 : run (run (Fto.Orbit.frame 4) a55) ((d55_1).map move) =
    run (Fto.Orbit.frame 4) v55_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a55) ((d55_1).map move) k =
      run (Fto.Orbit.frame 4) v55_1 k := by decide +kernel
  exact h k
def ds55 : List (List Shift) := [d55_0,d55_1]
theorem clear55 : clearsList ds55 := by unfold clearsList; decide +kernel
theorem valid55 (d : List Shift) (hd : d ∈ ds55) :
    within (run (run (Fto.Orbit.frame 4) a55) (d.map move)) 14 := by
  simp only [ds55,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq55_0]
    exact frameBound 4 v55_0 14 (by decide)
  · rw [eq55_1]
    exact frameBound 4 v55_1 14 (by decide)
theorem covered55 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a55) (w.map move)) 23 :=
  weightedList ds55 (frameBound 4 a55 13 (by decide)) (valid55) clear55 w
def a56 : List Move := ([11,4,3,13,8,4,2,6,8,13,0,5,5] : List Nat).map (Fin.ofNat 16)

def v56_0 : List Move := ([11,4,3,13,8,4,2,6,8,13,1,0,13,2] : List Nat).map (Fin.ofNat 16)
def d56_0 : List Shift := ([4,3,1,7,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq56_0 : run (run (Fto.Orbit.frame 4) a56) ((d56_0).map move) =
    run (Fto.Orbit.frame 4) v56_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a56) ((d56_0).map move) k =
      run (Fto.Orbit.frame 4) v56_0 k := by decide +kernel
  exact h k

def v56_1 : List Move := ([11,4,3,13,8,4,2,6,8,13,9,0,13,10] : List Nat).map (Fin.ofNat 16)
def d56_1 : List Shift := ([4,5,0,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq56_1 : run (run (Fto.Orbit.frame 4) a56) ((d56_1).map move) =
    run (Fto.Orbit.frame 4) v56_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a56) ((d56_1).map move) k =
      run (Fto.Orbit.frame 4) v56_1 k := by decide +kernel
  exact h k
def ds56 : List (List Shift) := [d56_0,d56_1]
theorem clear56 : clearsList ds56 := by unfold clearsList; decide +kernel
theorem valid56 (d : List Shift) (hd : d ∈ ds56) :
    within (run (run (Fto.Orbit.frame 4) a56) (d.map move)) 14 := by
  simp only [ds56,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq56_0]
    exact frameBound 4 v56_0 14 (by decide)
  · rw [eq56_1]
    exact frameBound 4 v56_1 14 (by decide)
theorem covered56 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a56) (w.map move)) 23 :=
  weightedList ds56 (frameBound 4 a56 13 (by decide)) (valid56) clear56 w
def a57 : List Move := ([12,10,4,11,14,13,12,3,10,6,5,2,2] : List Nat).map (Fin.ofNat 16)

def v57_0 : List Move := ([12,10,4,11,14,13,12,3,10,6,9,5,10,8] : List Nat).map (Fin.ofNat 16)
def d57_0 : List Shift := ([2,7,5,3,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq57_0 : run (run (Fto.Orbit.frame 4) a57) ((d57_0).map move) =
    run (Fto.Orbit.frame 4) v57_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a57) ((d57_0).map move) k =
      run (Fto.Orbit.frame 4) v57_0 k := by decide +kernel
  exact h k

def v57_1 : List Move := ([12,10,4,11,14,13,12,3,10,6,10,0,9,8] : List Nat).map (Fin.ofNat 16)
def d57_1 : List Shift := ([2,7,6,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq57_1 : run (run (Fto.Orbit.frame 4) a57) ((d57_1).map move) =
    run (Fto.Orbit.frame 4) v57_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a57) ((d57_1).map move) k =
      run (Fto.Orbit.frame 4) v57_1 k := by decide +kernel
  exact h k
def ds57 : List (List Shift) := [d57_0,d57_1]
theorem clear57 : clearsList ds57 := by unfold clearsList; decide +kernel
theorem valid57 (d : List Shift) (hd : d ∈ ds57) :
    within (run (run (Fto.Orbit.frame 4) a57) (d.map move)) 14 := by
  simp only [ds57,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq57_0]
    exact frameBound 4 v57_0 14 (by decide)
  · rw [eq57_1]
    exact frameBound 4 v57_1 14 (by decide)
theorem covered57 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a57) (w.map move)) 23 :=
  weightedList ds57 (frameBound 4 a57 13 (by decide)) (valid57) clear57 w
def a58 : List Move := ([13,4,8,4,2,6,7,4,15,12,13,8,8] : List Nat).map (Fin.ofNat 16)

def v58_0 : List Move := ([13,4,8,4,2,6,7,4,15,12,9,10,1,13] : List Nat).map (Fin.ofNat 16)
def d58_0 : List Shift := ([4,5,3,6,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq58_0 : run (run (Fto.Orbit.frame 4) a58) ((d58_0).map move) =
    run (Fto.Orbit.frame 4) v58_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a58) ((d58_0).map move) k =
      run (Fto.Orbit.frame 4) v58_0 k := by decide +kernel
  exact h k

def v58_1 : List Move := ([13,4,8,4,2,6,7,4,15,12,9,13,0,10] : List Nat).map (Fin.ofNat 16)
def d58_1 : List Shift := ([4,5,0,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq58_1 : run (run (Fto.Orbit.frame 4) a58) ((d58_1).map move) =
    run (Fto.Orbit.frame 4) v58_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a58) ((d58_1).map move) k =
      run (Fto.Orbit.frame 4) v58_1 k := by decide +kernel
  exact h k
def ds58 : List (List Shift) := [d58_0,d58_1]
theorem clear58 : clearsList ds58 := by unfold clearsList; decide +kernel
theorem valid58 (d : List Shift) (hd : d ∈ ds58) :
    within (run (run (Fto.Orbit.frame 4) a58) (d.map move)) 14 := by
  simp only [ds58,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq58_0]
    exact frameBound 4 v58_0 14 (by decide)
  · rw [eq58_1]
    exact frameBound 4 v58_1 14 (by decide)
theorem covered58 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a58) (w.map move)) 23 :=
  weightedList ds58 (frameBound 4 a58 13 (by decide)) (valid58) clear58 w
def a59 : List Move := ([13,14,4,6,8,4,2,12,6,4,13,8,8] : List Nat).map (Fin.ofNat 16)

def v59_0 : List Move := ([13,14,4,6,8,4,2,12,6,4,9,10,1,13] : List Nat).map (Fin.ofNat 16)
def d59_0 : List Shift := ([4,5,3,6,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq59_0 : run (run (Fto.Orbit.frame 4) a59) ((d59_0).map move) =
    run (Fto.Orbit.frame 4) v59_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a59) ((d59_0).map move) k =
      run (Fto.Orbit.frame 4) v59_0 k := by decide +kernel
  exact h k

def v59_1 : List Move := ([13,14,4,6,8,4,2,12,6,4,9,13,0,10] : List Nat).map (Fin.ofNat 16)
def d59_1 : List Shift := ([4,5,0,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq59_1 : run (run (Fto.Orbit.frame 4) a59) ((d59_1).map move) =
    run (Fto.Orbit.frame 4) v59_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a59) ((d59_1).map move) k =
      run (Fto.Orbit.frame 4) v59_1 k := by decide +kernel
  exact h k
def ds59 : List (List Shift) := [d59_0,d59_1]
theorem clear59 : clearsList ds59 := by unfold clearsList; decide +kernel
theorem valid59 (d : List Shift) (hd : d ∈ ds59) :
    within (run (run (Fto.Orbit.frame 4) a59) (d.map move)) 14 := by
  simp only [ds59,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq59_0]
    exact frameBound 4 v59_0 14 (by decide)
  · rw [eq59_1]
    exact frameBound 4 v59_1 14 (by decide)
theorem covered59 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a59) (w.map move)) 23 :=
  weightedList ds59 (frameBound 4 a59 13 (by decide)) (valid59) clear59 w
def a60 : List Move := ([14,2,6,1,4,11,15,5,15,12,2,5,5] : List Nat).map (Fin.ofNat 16)

def v60_0 : List Move := ([14,2,6,1,4,11,15,5,15,12,0,2,13,1] : List Nat).map (Fin.ofNat 16)
def d60_0 : List Shift := ([6,3,0,7,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq60_0 : run (run (Fto.Orbit.frame 4) a60) ((d60_0).map move) =
    run (Fto.Orbit.frame 4) v60_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a60) ((d60_0).map move) k =
      run (Fto.Orbit.frame 4) v60_0 k := by decide +kernel
  exact h k

def v60_1 : List Move := ([14,2,6,1,4,11,15,5,15,12,0,13,1,8] : List Nat).map (Fin.ofNat 16)
def d60_1 : List Shift := ([3,6,0,7,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq60_1 : run (run (Fto.Orbit.frame 4) a60) ((d60_1).map move) =
    run (Fto.Orbit.frame 4) v60_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a60) ((d60_1).map move) k =
      run (Fto.Orbit.frame 4) v60_1 k := by decide +kernel
  exact h k
def ds60 : List (List Shift) := [d60_0,d60_1]
theorem clear60 : clearsList ds60 := by unfold clearsList; decide +kernel
theorem valid60 (d : List Shift) (hd : d ∈ ds60) :
    within (run (run (Fto.Orbit.frame 4) a60) (d.map move)) 14 := by
  simp only [ds60,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq60_0]
    exact frameBound 4 v60_0 14 (by decide)
  · rw [eq60_1]
    exact frameBound 4 v60_1 14 (by decide)
theorem covered60 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a60) (w.map move)) 23 :=
  weightedList ds60 (frameBound 4 a60 13 (by decide)) (valid60) clear60 w
def a61 : List Move := ([14,15,2,13,2,5,11,7,6,2,1,5,5] : List Nat).map (Fin.ofNat 16)

def v61_0 : List Move := ([14,15,2,13,2,5,11,7,6,2,0,10,1,8] : List Nat).map (Fin.ofNat 16)
def d61_0 : List Shift := ([3,5,0,6,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq61_0 : run (run (Fto.Orbit.frame 4) a61) ((d61_0).map move) =
    run (Fto.Orbit.frame 4) v61_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a61) ((d61_0).map move) k =
      run (Fto.Orbit.frame 4) v61_0 k := by decide +kernel
  exact h k

def v61_1 : List Move := ([14,15,2,13,2,5,11,7,6,2,10,1,13,8] : List Nat).map (Fin.ofNat 16)
def d61_1 : List Shift := ([5,6,1,7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq61_1 : run (run (Fto.Orbit.frame 4) a61) ((d61_1).map move) =
    run (Fto.Orbit.frame 4) v61_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a61) ((d61_1).map move) k =
      run (Fto.Orbit.frame 4) v61_1 k := by decide +kernel
  exact h k
def ds61 : List (List Shift) := [d61_0,d61_1]
theorem clear61 : clearsList ds61 := by unfold clearsList; decide +kernel
theorem valid61 (d : List Shift) (hd : d ∈ ds61) :
    within (run (run (Fto.Orbit.frame 4) a61) (d.map move)) 14 := by
  simp only [ds61,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq61_0]
    exact frameBound 4 v61_0 14 (by decide)
  · rw [eq61_1]
    exact frameBound 4 v61_1 14 (by decide)
theorem covered61 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a61) (w.map move)) 23 :=
  weightedList ds61 (frameBound 4 a61 13 (by decide)) (valid61) clear61 w
def a62 : List Move := ([3,0,1,11,4,15,4,9,5,11,9,5,5] : List Nat).map (Fin.ofNat 16)

def v62_0 : List Move := ([3,0,1,11,4,15,4,9,5,11,8,2,0,9] : List Nat).map (Fin.ofNat 16)
def d62_0 : List Shift := ([5,3,1,4,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq62_0 : run (run (Fto.Orbit.frame 5) a62) ((d62_0).map move) =
    run (Fto.Orbit.frame 5) v62_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a62) ((d62_0).map move) k =
      run (Fto.Orbit.frame 5) v62_0 k := by decide +kernel
  exact h k

def v62_1 : List Move := ([3,0,1,11,4,15,4,9,5,11,13,0,2,8] : List Nat).map (Fin.ofNat 16)
def d62_1 : List Shift := ([4,3,1,7,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq62_1 : run (run (Fto.Orbit.frame 5) a62) ((d62_1).map move) =
    run (Fto.Orbit.frame 5) v62_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a62) ((d62_1).map move) k =
      run (Fto.Orbit.frame 5) v62_1 k := by decide +kernel
  exact h k
def ds62 : List (List Shift) := [d62_0,d62_1]
theorem clear62 : clearsList ds62 := by unfold clearsList; decide +kernel
theorem valid62 (d : List Shift) (hd : d ∈ ds62) :
    within (run (run (Fto.Orbit.frame 5) a62) (d.map move)) 14 := by
  simp only [ds62,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq62_0]
    exact frameBound 5 v62_0 14 (by decide)
  · rw [eq62_1]
    exact frameBound 5 v62_1 14 (by decide)
theorem covered62 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) a62) (w.map move)) 23 :=
  weightedList ds62 (frameBound 5 a62 13 (by decide)) (valid62) clear62 w
def a63 : List Move := ([9,4,9,10,3,4,9,2,5,10,6,9,9] : List Nat).map (Fin.ofNat 16)

def v63_0 : List Move := ([9,4,9,10,3,4,9,2,5,10,9,6,0,9] : List Nat).map (Fin.ofNat 16)
def d63_0 : List Shift := ([1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq63_0 : run (run (Fto.Orbit.frame 5) a63) ((d63_0).map move) =
    run (Fto.Orbit.frame 5) v63_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a63) ((d63_0).map move) k =
      run (Fto.Orbit.frame 5) v63_0 k := by decide +kernel
  exact h k

def v63_1 : List Move := ([9,4,9,10,3,4,9,2,5,10,9,6,8,9] : List Nat).map (Fin.ofNat 16)
def d63_1 : List Shift := ([1,4,5] : List Nat).map (Fin.ofNat 8)
theorem eq63_1 : run (run (Fto.Orbit.frame 5) a63) ((d63_1).map move) =
    run (Fto.Orbit.frame 5) v63_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a63) ((d63_1).map move) k =
      run (Fto.Orbit.frame 5) v63_1 k := by decide +kernel
  exact h k
def ds63 : List (List Shift) := [d63_0,d63_1]
theorem clear63 : clearsList ds63 := by unfold clearsList; decide +kernel
theorem valid63 (d : List Shift) (hd : d ∈ ds63) :
    within (run (run (Fto.Orbit.frame 5) a63) (d.map move)) 14 := by
  simp only [ds63,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq63_0]
    exact frameBound 5 v63_0 14 (by decide)
  · rw [eq63_1]
    exact frameBound 5 v63_1 14 (by decide)
theorem covered63 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) a63) (w.map move)) 23 :=
  weightedList ds63 (frameBound 5 a63 13 (by decide)) (valid63) clear63 w
def a64 : List Move := ([12,9,6,10,6,0,11,12,5,15,13,8,8] : List Nat).map (Fin.ofNat 16)

def v64_0 : List Move := ([12,9,6,10,6,0,11,12,5,15,0,10,1,2] : List Nat).map (Fin.ofNat 16)
def d64_0 : List Shift := ([4,3,0,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq64_0 : run (run (Fto.Orbit.frame 5) a64) ((d64_0).map move) =
    run (Fto.Orbit.frame 5) v64_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a64) ((d64_0).map move) k =
      run (Fto.Orbit.frame 5) v64_0 k := by decide +kernel
  exact h k

def v64_1 : List Move := ([12,9,6,10,6,0,11,12,5,15,9,0,10,1] : List Nat).map (Fin.ofNat 16)
def d64_1 : List Shift := ([4,3,5,0,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq64_1 : run (run (Fto.Orbit.frame 5) a64) ((d64_1).map move) =
    run (Fto.Orbit.frame 5) v64_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a64) ((d64_1).map move) k =
      run (Fto.Orbit.frame 5) v64_1 k := by decide +kernel
  exact h k
def ds64 : List (List Shift) := [d64_0,d64_1]
theorem clear64 : clearsList ds64 := by unfold clearsList; decide +kernel
theorem valid64 (d : List Shift) (hd : d ∈ ds64) :
    within (run (run (Fto.Orbit.frame 5) a64) (d.map move)) 14 := by
  simp only [ds64,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq64_0]
    exact frameBound 5 v64_0 14 (by decide)
  · rw [eq64_1]
    exact frameBound 5 v64_1 14 (by decide)
theorem covered64 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) a64) (w.map move)) 23 :=
  weightedList ds64 (frameBound 5 a64 13 (by decide)) (valid64) clear64 w
def a65 : List Move := ([5,7,9,11,7,9,4,3,12,6,2,11,10] : List Nat).map (Fin.ofNat 16)

def v65_0 : List Move := ([5,7,9,11,7,9,4,3,12,6,11,0,5,8] : List Nat).map (Fin.ofNat 16)
def d65_0 : List Shift := ([0,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq65_0 : run (run (Fto.Orbit.frame 6) a65) ((d65_0).map move) =
    run (Fto.Orbit.frame 6) v65_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a65) ((d65_0).map move) k =
      run (Fto.Orbit.frame 6) v65_0 k := by decide +kernel
  exact h k

def v65_1 : List Move := ([5,7,9,11,7,9,4,3,12,6,11,0,13,8] : List Nat).map (Fin.ofNat 16)
def d65_1 : List Shift := ([0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq65_1 : run (run (Fto.Orbit.frame 6) a65) ((d65_1).map move) =
    run (Fto.Orbit.frame 6) v65_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a65) ((d65_1).map move) k =
      run (Fto.Orbit.frame 6) v65_1 k := by decide +kernel
  exact h k
def ds65 : List (List Shift) := [d65_0,d65_1]
theorem clear65 : clearsList ds65 := by unfold clearsList; decide +kernel
theorem valid65 (d : List Shift) (hd : d ∈ ds65) :
    within (run (run (Fto.Orbit.frame 6) a65) (d.map move)) 14 := by
  simp only [ds65,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq65_0]
    exact frameBound 6 v65_0 14 (by decide)
  · rw [eq65_1]
    exact frameBound 6 v65_1 14 (by decide)
theorem covered65 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) a65) (w.map move)) 23 :=
  weightedList ds65 (frameBound 6 a65 13 (by decide)) (valid65) clear65 w
def a66 : List Move := ([6,4,0,11,15,0,6,11,13,7,1,2,2] : List Nat).map (Fin.ofNat 16)

def v66_0 : List Move := ([6,4,0,11,15,0,6,11,13,7,5,8,1,13] : List Nat).map (Fin.ofNat 16)
def d66_0 : List Shift := ([2,5,3,4,1,7] : List Nat).map (Fin.ofNat 8)
theorem eq66_0 : run (run (Fto.Orbit.frame 6) a66) ((d66_0).map move) =
    run (Fto.Orbit.frame 6) v66_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a66) ((d66_0).map move) k =
      run (Fto.Orbit.frame 6) v66_0 k := by decide +kernel
  exact h k

def v66_1 : List Move := ([6,4,0,11,15,0,6,11,13,7,5,10,1,8] : List Nat).map (Fin.ofNat 16)
def d66_1 : List Shift := ([2,5,3,6,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq66_1 : run (run (Fto.Orbit.frame 6) a66) ((d66_1).map move) =
    run (Fto.Orbit.frame 6) v66_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a66) ((d66_1).map move) k =
      run (Fto.Orbit.frame 6) v66_1 k := by decide +kernel
  exact h k

def v66_2 : List Move := ([6,4,0,11,15,0,6,11,13,7,10,5,8,13] : List Nat).map (Fin.ofNat 16)
def d66_2 : List Shift := ([5,6,3,4,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq66_2 : run (run (Fto.Orbit.frame 6) a66) ((d66_2).map move) =
    run (Fto.Orbit.frame 6) v66_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a66) ((d66_2).map move) k =
      run (Fto.Orbit.frame 6) v66_2 k := by decide +kernel
  exact h k
def ds66 : List (List Shift) := [d66_0,d66_1,d66_2]
theorem clear66 : clearsList ds66 := by unfold clearsList; decide +kernel
theorem valid66 (d : List Shift) (hd : d ∈ ds66) :
    within (run (run (Fto.Orbit.frame 6) a66) (d.map move)) 14 := by
  simp only [ds66,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl
  · rw [eq66_0]
    exact frameBound 6 v66_0 14 (by decide)
  · rw [eq66_1]
    exact frameBound 6 v66_1 14 (by decide)
  · rw [eq66_2]
    exact frameBound 6 v66_2 14 (by decide)
theorem covered66 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) a66) (w.map move)) 23 :=
  weightedList ds66 (frameBound 6 a66 13 (by decide)) (valid66) clear66 w
def a67 : List Move := ([7,4,2,4,0,9,6,4,0,3,13,9,9] : List Nat).map (Fin.ofNat 16)

def v67_0 : List Move := ([7,4,2,4,0,9,6,4,0,3,1,8,2,0] : List Nat).map (Fin.ofNat 16)
def d67_0 : List Shift := ([5,3,1,4,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq67_0 : run (run (Fto.Orbit.frame 6) a67) ((d67_0).map move) =
    run (Fto.Orbit.frame 6) v67_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a67) ((d67_0).map move) k =
      run (Fto.Orbit.frame 6) v67_0 k := by decide +kernel
  exact h k

def v67_1 : List Move := ([7,4,2,4,0,9,6,4,0,3,8,1,13,2] : List Nat).map (Fin.ofNat 16)
def d67_1 : List Shift := ([5,3,4,1,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq67_1 : run (run (Fto.Orbit.frame 6) a67) ((d67_1).map move) =
    run (Fto.Orbit.frame 6) v67_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a67) ((d67_1).map move) k =
      run (Fto.Orbit.frame 6) v67_1 k := by decide +kernel
  exact h k

def v67_2 : List Move := ([7,4,2,4,0,9,6,4,0,3,8,2,13,0] : List Nat).map (Fin.ofNat 16)
def d67_2 : List Shift := ([5,3,4,2,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq67_2 : run (run (Fto.Orbit.frame 6) a67) ((d67_2).map move) =
    run (Fto.Orbit.frame 6) v67_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a67) ((d67_2).map move) k =
      run (Fto.Orbit.frame 6) v67_2 k := by decide +kernel
  exact h k

def v67_3 : List Move := ([7,4,2,4,0,9,6,4,0,3,10,1,8,2] : List Nat).map (Fin.ofNat 16)
def d67_3 : List Shift := ([5,3,6,1,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq67_3 : run (run (Fto.Orbit.frame 6) a67) ((d67_3).map move) =
    run (Fto.Orbit.frame 6) v67_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a67) ((d67_3).map move) k =
      run (Fto.Orbit.frame 6) v67_3 k := by decide +kernel
  exact h k

def v67_4 : List Move := ([7,4,2,4,0,9,6,4,0,3,10,8,2,13] : List Nat).map (Fin.ofNat 16)
def d67_4 : List Shift := ([5,6,3,4,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq67_4 : run (run (Fto.Orbit.frame 6) a67) ((d67_4).map move) =
    run (Fto.Orbit.frame 6) v67_4 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a67) ((d67_4).map move) k =
      run (Fto.Orbit.frame 6) v67_4 k := by decide +kernel
  exact h k
def ds67 : List (List Shift) := [d67_0,d67_1,d67_2,d67_3,d67_4]
theorem clear67 : clearsList ds67 := by unfold clearsList; decide +kernel
theorem valid67 (d : List Shift) (hd : d ∈ ds67) :
    within (run (run (Fto.Orbit.frame 6) a67) (d.map move)) 14 := by
  simp only [ds67,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl | rfl
  · rw [eq67_0]
    exact frameBound 6 v67_0 14 (by decide)
  · rw [eq67_1]
    exact frameBound 6 v67_1 14 (by decide)
  · rw [eq67_2]
    exact frameBound 6 v67_2 14 (by decide)
  · rw [eq67_3]
    exact frameBound 6 v67_3 14 (by decide)
  · rw [eq67_4]
    exact frameBound 6 v67_4 14 (by decide)
theorem covered67 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) a67) (w.map move)) 23 :=
  weightedList ds67 (frameBound 6 a67 13 (by decide)) (valid67) clear67 w
def a68 : List Move := ([8,3,4,2,6,0,7,9,14,12,13,4,5] : List Nat).map (Fin.ofNat 16)

def v68_0 : List Move := ([8,3,4,2,6,0,7,9,14,12,4,9,2,1] : List Nat).map (Fin.ofNat 16)
def d68_0 : List Shift := ([5,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq68_0 : run (run (Fto.Orbit.frame 6) a68) ((d68_0).map move) =
    run (Fto.Orbit.frame 6) v68_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a68) ((d68_0).map move) k =
      run (Fto.Orbit.frame 6) v68_0 k := by decide +kernel
  exact h k

def v68_1 : List Move := ([8,3,4,2,6,0,7,9,14,12,4,9,10,1] : List Nat).map (Fin.ofNat 16)
def d68_1 : List Shift := ([5,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq68_1 : run (run (Fto.Orbit.frame 6) a68) ((d68_1).map move) =
    run (Fto.Orbit.frame 6) v68_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a68) ((d68_1).map move) k =
      run (Fto.Orbit.frame 6) v68_1 k := by decide +kernel
  exact h k
def ds68 : List (List Shift) := [d68_0,d68_1]
theorem clear68 : clearsList ds68 := by unfold clearsList; decide +kernel
theorem valid68 (d : List Shift) (hd : d ∈ ds68) :
    within (run (run (Fto.Orbit.frame 6) a68) (d.map move)) 14 := by
  simp only [ds68,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq68_0]
    exact frameBound 6 v68_0 14 (by decide)
  · rw [eq68_1]
    exact frameBound 6 v68_1 14 (by decide)
theorem covered68 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) a68) (w.map move)) 23 :=
  weightedList ds68 (frameBound 6 a68 13 (by decide)) (valid68) clear68 w
def a69 : List Move := ([15,5,11,9,4,14,8,10,1,11,2,5,5] : List Nat).map (Fin.ofNat 16)

def v69_0 : List Move := ([15,5,11,9,4,14,8,10,1,11,0,1,8,2] : List Nat).map (Fin.ofNat 16)
def d69_0 : List Shift := ([4,3,0,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq69_0 : run (run (Fto.Orbit.frame 6) a69) ((d69_0).map move) =
    run (Fto.Orbit.frame 6) v69_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a69) ((d69_0).map move) k =
      run (Fto.Orbit.frame 6) v69_0 k := by decide +kernel
  exact h k

def v69_1 : List Move := ([15,5,11,9,4,14,8,10,1,11,0,13,1,8] : List Nat).map (Fin.ofNat 16)
def d69_1 : List Shift := ([3,6,0,7,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq69_1 : run (run (Fto.Orbit.frame 6) a69) ((d69_1).map move) =
    run (Fto.Orbit.frame 6) v69_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a69) ((d69_1).map move) k =
      run (Fto.Orbit.frame 6) v69_1 k := by decide +kernel
  exact h k

def v69_2 : List Move := ([15,5,11,9,4,14,8,10,1,11,1,8,2,9] : List Nat).map (Fin.ofNat 16)
def d69_2 : List Shift := ([3,6,1,4,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq69_2 : run (run (Fto.Orbit.frame 6) a69) ((d69_2).map move) =
    run (Fto.Orbit.frame 6) v69_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a69) ((d69_2).map move) k =
      run (Fto.Orbit.frame 6) v69_2 k := by decide +kernel
  exact h k

def v69_3 : List Move := ([15,5,11,9,4,14,8,10,1,11,1,13,2,8] : List Nat).map (Fin.ofNat 16)
def d69_3 : List Shift := ([3,6,1,7,2,4] : List Nat).map (Fin.ofNat 8)
theorem eq69_3 : run (run (Fto.Orbit.frame 6) a69) ((d69_3).map move) =
    run (Fto.Orbit.frame 6) v69_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a69) ((d69_3).map move) k =
      run (Fto.Orbit.frame 6) v69_3 k := by decide +kernel
  exact h k

def v69_4 : List Move := ([15,5,11,9,4,14,8,10,1,11,13,1,8,9] : List Nat).map (Fin.ofNat 16)
def d69_4 : List Shift := ([6,1,7,4,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq69_4 : run (run (Fto.Orbit.frame 6) a69) ((d69_4).map move) =
    run (Fto.Orbit.frame 6) v69_4 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a69) ((d69_4).map move) k =
      run (Fto.Orbit.frame 6) v69_4 k := by decide +kernel
  exact h k
def ds69 : List (List Shift) := [d69_0,d69_1,d69_2,d69_3,d69_4]
theorem clear69 : clearsList ds69 := by unfold clearsList; decide +kernel
theorem valid69 (d : List Shift) (hd : d ∈ ds69) :
    within (run (run (Fto.Orbit.frame 6) a69) (d.map move)) 14 := by
  simp only [ds69,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl | rfl
  · rw [eq69_0]
    exact frameBound 6 v69_0 14 (by decide)
  · rw [eq69_1]
    exact frameBound 6 v69_1 14 (by decide)
  · rw [eq69_2]
    exact frameBound 6 v69_2 14 (by decide)
  · rw [eq69_3]
    exact frameBound 6 v69_3 14 (by decide)
  · rw [eq69_4]
    exact frameBound 6 v69_4 14 (by decide)
theorem covered69 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) a69) (w.map move)) 23 :=
  weightedList ds69 (frameBound 6 a69 13 (by decide)) (valid69) clear69 w
def a70 : List Move := ([1,13,8,4,14,4,6,15,0,4,1,2,2] : List Nat).map (Fin.ofNat 16)

def v70_0 : List Move := ([1,13,8,4,14,4,6,15,0,4,0,5,8,1] : List Nat).map (Fin.ofNat 16)
def d70_0 : List Shift := ([4,2,0,5,3,1] : List Nat).map (Fin.ofNat 8)
theorem eq70_0 : run (run (Fto.Orbit.frame 7) a70) ((d70_0).map move) =
    run (Fto.Orbit.frame 7) v70_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a70) ((d70_0).map move) k =
      run (Fto.Orbit.frame 7) v70_0 k := by decide +kernel
  exact h k

def v70_1 : List Move := ([1,13,8,4,14,4,6,15,0,4,0,10,5,8] : List Nat).map (Fin.ofNat 16)
def d70_1 : List Shift := ([2,5,0,6,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq70_1 : run (run (Fto.Orbit.frame 7) a70) ((d70_1).map move) =
    run (Fto.Orbit.frame 7) v70_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a70) ((d70_1).map move) k =
      run (Fto.Orbit.frame 7) v70_1 k := by decide +kernel
  exact h k

def v70_2 : List Move := ([1,13,8,4,14,4,6,15,0,4,5,10,1,8] : List Nat).map (Fin.ofNat 16)
def d70_2 : List Shift := ([2,5,3,6,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq70_2 : run (run (Fto.Orbit.frame 7) a70) ((d70_2).map move) =
    run (Fto.Orbit.frame 7) v70_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a70) ((d70_2).map move) k =
      run (Fto.Orbit.frame 7) v70_2 k := by decide +kernel
  exact h k
def ds70 : List (List Shift) := [d70_0,d70_1,d70_2]
theorem clear70 : clearsList ds70 := by unfold clearsList; decide +kernel
theorem valid70 (d : List Shift) (hd : d ∈ ds70) :
    within (run (run (Fto.Orbit.frame 7) a70) (d.map move)) 14 := by
  simp only [ds70,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl
  · rw [eq70_0]
    exact frameBound 7 v70_0 14 (by decide)
  · rw [eq70_1]
    exact frameBound 7 v70_1 14 (by decide)
  · rw [eq70_2]
    exact frameBound 7 v70_2 14 (by decide)
theorem covered70 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) a70) (w.map move)) 23 :=
  weightedList ds70 (frameBound 7 a70 13 (by decide)) (valid70) clear70 w
def a71 : List Move := ([8,7,10,1,14,15,10,1,15,5,10,13,13] : List Nat).map (Fin.ofNat 16)

def v71_0 : List Move := ([8,7,10,1,14,15,10,1,15,5,1,10,5,0] : List Nat).map (Fin.ofNat 16)
def d71_0 : List Shift := ([2,1,6,3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq71_0 : run (run (Fto.Orbit.frame 7) a71) ((d71_0).map move) =
    run (Fto.Orbit.frame 7) v71_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a71) ((d71_0).map move) k =
      run (Fto.Orbit.frame 7) v71_0 k := by decide +kernel
  exact h k

def v71_1 : List Move := ([8,7,10,1,14,15,10,1,15,5,8,1,10,0] : List Nat).map (Fin.ofNat 16)
def d71_1 : List Shift := ([7,2,4,1,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq71_1 : run (run (Fto.Orbit.frame 7) a71) ((d71_1).map move) =
    run (Fto.Orbit.frame 7) v71_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a71) ((d71_1).map move) k =
      run (Fto.Orbit.frame 7) v71_1 k := by decide +kernel
  exact h k

def v71_2 : List Move := ([8,7,10,1,14,15,10,1,15,5,9,8,1,10] : List Nat).map (Fin.ofNat 16)
def d71_2 : List Shift := ([1,7,5,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq71_2 : run (run (Fto.Orbit.frame 7) a71) ((d71_2).map move) =
    run (Fto.Orbit.frame 7) v71_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a71) ((d71_2).map move) k =
      run (Fto.Orbit.frame 7) v71_2 k := by decide +kernel
  exact h k

def v71_3 : List Move := ([8,7,10,1,14,15,10,1,15,5,9,10,5,8] : List Nat).map (Fin.ofNat 16)
def d71_3 : List Shift := ([2,7,5,3,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq71_3 : run (run (Fto.Orbit.frame 7) a71) ((d71_3).map move) =
    run (Fto.Orbit.frame 7) v71_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a71) ((d71_3).map move) k =
      run (Fto.Orbit.frame 7) v71_3 k := by decide +kernel
  exact h k
def ds71 : List (List Shift) := [d71_0,d71_1,d71_2,d71_3]
theorem clear71 : clearsList ds71 := by unfold clearsList; decide +kernel
theorem valid71 (d : List Shift) (hd : d ∈ ds71) :
    within (run (run (Fto.Orbit.frame 7) a71) (d.map move)) 14 := by
  simp only [ds71,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq71_0]
    exact frameBound 7 v71_0 14 (by decide)
  · rw [eq71_1]
    exact frameBound 7 v71_1 14 (by decide)
  · rw [eq71_2]
    exact frameBound 7 v71_2 14 (by decide)
  · rw [eq71_3]
    exact frameBound 7 v71_3 14 (by decide)
theorem covered71 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) a71) (w.map move)) 23 :=
  weightedList ds71 (frameBound 7 a71 13 (by decide)) (valid71) clear71 w
def a72 : List Move := ([2,13,0,4,10,0,13,10,7,3,10,13,13] : List Nat).map (Fin.ofNat 16)

def v72_0 : List Move := ([2,13,0,4,10,0,13,10,7,3,9,8,1,10] : List Nat).map (Fin.ofNat 16)
def d72_0 : List Shift := ([1,7,5,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq72_0 : run (run (Fto.Orbit.frame 8) a72) ((d72_0).map move) =
    run (Fto.Orbit.frame 8) v72_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a72) ((d72_0).map move) k =
      run (Fto.Orbit.frame 8) v72_0 k := by decide +kernel
  exact h k

def v72_1 : List Move := ([2,13,0,4,10,0,13,10,7,3,9,10,5,8] : List Nat).map (Fin.ofNat 16)
def d72_1 : List Shift := ([2,7,5,3,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq72_1 : run (run (Fto.Orbit.frame 8) a72) ((d72_1).map move) =
    run (Fto.Orbit.frame 8) v72_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a72) ((d72_1).map move) k =
      run (Fto.Orbit.frame 8) v72_1 k := by decide +kernel
  exact h k
def ds72 : List (List Shift) := [d72_0,d72_1]
theorem clear72 : clearsList ds72 := by unfold clearsList; decide +kernel
theorem valid72 (d : List Shift) (hd : d ∈ ds72) :
    within (run (run (Fto.Orbit.frame 8) a72) (d.map move)) 14 := by
  simp only [ds72,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq72_0]
    exact frameBound 8 v72_0 14 (by decide)
  · rw [eq72_1]
    exact frameBound 8 v72_1 14 (by decide)
theorem covered72 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) a72) (w.map move)) 23 :=
  weightedList ds72 (frameBound 8 a72 13 (by decide)) (valid72) clear72 w
def a73 : List Move := ([5,10,1,10,12,2,6,15,3,1,5,2,2] : List Nat).map (Fin.ofNat 16)

def v73_0 : List Move := ([5,10,1,10,12,2,6,15,3,1,1,10,0,9] : List Nat).map (Fin.ofNat 16)
def d73_0 : List Shift := ([2,7,1,6,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq73_0 : run (run (Fto.Orbit.frame 8) a73) ((d73_0).map move) =
    run (Fto.Orbit.frame 8) v73_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a73) ((d73_0).map move) k =
      run (Fto.Orbit.frame 8) v73_0 k := by decide +kernel
  exact h k

def v73_1 : List Move := ([5,10,1,10,12,2,6,15,3,1,10,0,9,8] : List Nat).map (Fin.ofNat 16)
def d73_1 : List Shift := ([2,7,6,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq73_1 : run (run (Fto.Orbit.frame 8) a73) ((d73_1).map move) =
    run (Fto.Orbit.frame 8) v73_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a73) ((d73_1).map move) k =
      run (Fto.Orbit.frame 8) v73_1 k := by decide +kernel
  exact h k
def ds73 : List (List Shift) := [d73_0,d73_1]
theorem clear73 : clearsList ds73 := by unfold clearsList; decide +kernel
theorem valid73 (d : List Shift) (hd : d ∈ ds73) :
    within (run (run (Fto.Orbit.frame 8) a73) (d.map move)) 14 := by
  simp only [ds73,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq73_0]
    exact frameBound 8 v73_0 14 (by decide)
  · rw [eq73_1]
    exact frameBound 8 v73_1 14 (by decide)
theorem covered73 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) a73) (w.map move)) 23 :=
  weightedList ds73 (frameBound 8 a73 13 (by decide)) (valid73) clear73 w
def a74 : List Move := ([8,1,12,8,14,5,10,13,15,1,2,11,10] : List Nat).map (Fin.ofNat 16)

def v74_0 : List Move := ([8,1,12,8,14,5,10,13,15,1,11,5,0,13] : List Nat).map (Fin.ofNat 16)
def d74_0 : List Shift := ([3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq74_0 : run (run (Fto.Orbit.frame 8) a74) ((d74_0).map move) =
    run (Fto.Orbit.frame 8) v74_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a74) ((d74_0).map move) k =
      run (Fto.Orbit.frame 8) v74_0 k := by decide +kernel
  exact h k

def v74_1 : List Move := ([8,1,12,8,14,5,10,13,15,1,11,5,8,13] : List Nat).map (Fin.ofNat 16)
def d74_1 : List Shift := ([3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq74_1 : run (run (Fto.Orbit.frame 8) a74) ((d74_1).map move) =
    run (Fto.Orbit.frame 8) v74_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a74) ((d74_1).map move) k =
      run (Fto.Orbit.frame 8) v74_1 k := by decide +kernel
  exact h k
def ds74 : List (List Shift) := [d74_0,d74_1]
theorem clear74 : clearsList ds74 := by unfold clearsList; decide +kernel
theorem valid74 (d : List Shift) (hd : d ∈ ds74) :
    within (run (run (Fto.Orbit.frame 8) a74) (d.map move)) 14 := by
  simp only [ds74,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq74_0]
    exact frameBound 8 v74_0 14 (by decide)
  · rw [eq74_1]
    exact frameBound 8 v74_1 14 (by decide)
theorem covered74 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) a74) (w.map move)) 23 :=
  weightedList ds74 (frameBound 8 a74 13 (by decide)) (valid74) clear74 w
def a75 : List Move := ([13,3,12,0,2,13,12,10,5,10,5,0,0] : List Nat).map (Fin.ofNat 16)

def v75_0 : List Move := ([13,3,12,0,2,13,12,10,5,10,1,10,5,9] : List Nat).map (Fin.ofNat 16)
def d75_0 : List Shift := ([0,7,1,6,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq75_0 : run (run (Fto.Orbit.frame 8) a75) ((d75_0).map move) =
    run (Fto.Orbit.frame 8) v75_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a75) ((d75_0).map move) k =
      run (Fto.Orbit.frame 8) v75_0 k := by decide +kernel
  exact h k

def v75_1 : List Move := ([13,3,12,0,2,13,12,10,5,10,2,1,10,5] : List Nat).map (Fin.ofNat 16)
def d75_1 : List Shift := ([0,2,7,1,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq75_1 : run (run (Fto.Orbit.frame 8) a75) ((d75_1).map move) =
    run (Fto.Orbit.frame 8) v75_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a75) ((d75_1).map move) k =
      run (Fto.Orbit.frame 8) v75_1 k := by decide +kernel
  exact h k
def ds75 : List (List Shift) := [d75_0,d75_1]
theorem clear75 : clearsList ds75 := by unfold clearsList; decide +kernel
theorem valid75 (d : List Shift) (hd : d ∈ ds75) :
    within (run (run (Fto.Orbit.frame 8) a75) (d.map move)) 14 := by
  simp only [ds75,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq75_0]
    exact frameBound 8 v75_0 14 (by decide)
  · rw [eq75_1]
    exact frameBound 8 v75_1 14 (by decide)
theorem covered75 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) a75) (w.map move)) 23 :=
  weightedList ds75 (frameBound 8 a75 13 (by decide)) (valid75) clear75 w
def a76 : List Move := ([13,9,12,11,10,1,12,14,12,13,10,9,9] : List Nat).map (Fin.ofNat 16)

def v76_0 : List Move := ([13,9,12,11,10,1,12,14,12,13,0,10,1,5] : List Nat).map (Fin.ofNat 16)
def d76_0 : List Shift := ([5,2,0,6,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq76_0 : run (run (Fto.Orbit.frame 8) a76) ((d76_0).map move) =
    run (Fto.Orbit.frame 8) v76_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a76) ((d76_0).map move) k =
      run (Fto.Orbit.frame 8) v76_0 k := by decide +kernel
  exact h k

def v76_1 : List Move := ([13,9,12,11,10,1,12,14,12,13,13,0,10,5] : List Nat).map (Fin.ofNat 16)
def d76_1 : List Shift := ([5,2,7,0,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq76_1 : run (run (Fto.Orbit.frame 8) a76) ((d76_1).map move) =
    run (Fto.Orbit.frame 8) v76_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 8) a76) ((d76_1).map move) k =
      run (Fto.Orbit.frame 8) v76_1 k := by decide +kernel
  exact h k
def ds76 : List (List Shift) := [d76_0,d76_1]
theorem clear76 : clearsList ds76 := by unfold clearsList; decide +kernel
theorem valid76 (d : List Shift) (hd : d ∈ ds76) :
    within (run (run (Fto.Orbit.frame 8) a76) (d.map move)) 14 := by
  simp only [ds76,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq76_0]
    exact frameBound 8 v76_0 14 (by decide)
  · rw [eq76_1]
    exact frameBound 8 v76_1 14 (by decide)
theorem covered76 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) a76) (w.map move)) 23 :=
  weightedList ds76 (frameBound 8 a76 13 (by decide)) (valid76) clear76 w
def a77 : List Move := ([0,9,0,14,11,10,9,10,0,11,0,9,9] : List Nat).map (Fin.ofNat 16)

def v77_0 : List Move := ([0,9,0,14,11,10,9,10,0,11,1,10,13,2] : List Nat).map (Fin.ofNat 16)
def d77_0 : List Shift := ([5,4,1,6,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq77_0 : run (run (Fto.Orbit.frame 9) a77) ((d77_0).map move) =
    run (Fto.Orbit.frame 9) v77_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a77) ((d77_0).map move) k =
      run (Fto.Orbit.frame 9) v77_0 k := by decide +kernel
  exact h k

def v77_1 : List Move := ([0,9,0,14,11,10,9,10,0,11,2,13,10,0] : List Nat).map (Fin.ofNat 16)
def d77_1 : List Shift := ([0,5,4,2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq77_1 : run (run (Fto.Orbit.frame 9) a77) ((d77_1).map move) =
    run (Fto.Orbit.frame 9) v77_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a77) ((d77_1).map move) k =
      run (Fto.Orbit.frame 9) v77_1 k := by decide +kernel
  exact h k
def ds77 : List (List Shift) := [d77_0,d77_1]
theorem clear77 : clearsList ds77 := by unfold clearsList; decide +kernel
theorem valid77 (d : List Shift) (hd : d ∈ ds77) :
    within (run (run (Fto.Orbit.frame 9) a77) (d.map move)) 14 := by
  simp only [ds77,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq77_0]
    exact frameBound 9 v77_0 14 (by decide)
  · rw [eq77_1]
    exact frameBound 9 v77_1 14 (by decide)
theorem covered77 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a77) (w.map move)) 23 :=
  weightedList ds77 (frameBound 9 a77 13 (by decide)) (valid77) clear77 w
def a78 : List Move := ([2,15,5,0,6,10,4,5,15,14,9,1,1] : List Nat).map (Fin.ofNat 16)

def v78_0 : List Move := ([2,15,5,0,6,10,4,5,15,14,8,5,0,1] : List Nat).map (Fin.ofNat 16)
def d78_0 : List Shift := ([5,4,3,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq78_0 : run (run (Fto.Orbit.frame 9) a78) ((d78_0).map move) =
    run (Fto.Orbit.frame 9) v78_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a78) ((d78_0).map move) k =
      run (Fto.Orbit.frame 9) v78_0 k := by decide +kernel
  exact h k

def v78_1 : List Move := ([2,15,5,0,6,10,4,5,15,14,8,13,0,1] : List Nat).map (Fin.ofNat 16)
def d78_1 : List Shift := ([5,4,7,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq78_1 : run (run (Fto.Orbit.frame 9) a78) ((d78_1).map move) =
    run (Fto.Orbit.frame 9) v78_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a78) ((d78_1).map move) k =
      run (Fto.Orbit.frame 9) v78_1 k := by decide +kernel
  exact h k
def ds78 : List (List Shift) := [d78_0,d78_1]
theorem clear78 : clearsList ds78 := by unfold clearsList; decide +kernel
theorem valid78 (d : List Shift) (hd : d ∈ ds78) :
    within (run (run (Fto.Orbit.frame 9) a78) (d.map move)) 14 := by
  simp only [ds78,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq78_0]
    exact frameBound 9 v78_0 14 (by decide)
  · rw [eq78_1]
    exact frameBound 9 v78_1 14 (by decide)
theorem covered78 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a78) (w.map move)) 23 :=
  weightedList ds78 (frameBound 9 a78 13 (by decide)) (valid78) clear78 w
def a79 : List Move := ([4,3,4,0,15,1,13,7,14,12,10,2,2] : List Nat).map (Fin.ofNat 16)

def v79_0 : List Move := ([4,3,4,0,15,1,13,7,14,12,2,5,0,13] : List Nat).map (Fin.ofNat 16)
def d79_0 : List Shift := ([3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq79_0 : run (run (Fto.Orbit.frame 9) a79) ((d79_0).map move) =
    run (Fto.Orbit.frame 9) v79_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a79) ((d79_0).map move) k =
      run (Fto.Orbit.frame 9) v79_0 k := by decide +kernel
  exact h k

def v79_1 : List Move := ([4,3,4,0,15,1,13,7,14,12,2,5,8,13] : List Nat).map (Fin.ofNat 16)
def d79_1 : List Shift := ([3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq79_1 : run (run (Fto.Orbit.frame 9) a79) ((d79_1).map move) =
    run (Fto.Orbit.frame 9) v79_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a79) ((d79_1).map move) k =
      run (Fto.Orbit.frame 9) v79_1 k := by decide +kernel
  exact h k
def ds79 : List (List Shift) := [d79_0,d79_1]
theorem clear79 : clearsList ds79 := by unfold clearsList; decide +kernel
theorem valid79 (d : List Shift) (hd : d ∈ ds79) :
    within (run (run (Fto.Orbit.frame 9) a79) (d.map move)) 14 := by
  simp only [ds79,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq79_0]
    exact frameBound 9 v79_0 14 (by decide)
  · rw [eq79_1]
    exact frameBound 9 v79_1 14 (by decide)
theorem covered79 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a79) (w.map move)) 23 :=
  weightedList ds79 (frameBound 9 a79 13 (by decide)) (valid79) clear79 w
def a80 : List Move := ([4,15,11,9,13,7,9,3,11,4,0,5,5] : List Nat).map (Fin.ofNat 16)

def v80_0 : List Move := ([4,15,11,9,13,7,9,3,11,4,1,2,9,0] : List Nat).map (Fin.ofNat 16)
def d80_0 : List Shift := ([5,3,1,4,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq80_0 : run (run (Fto.Orbit.frame 9) a80) ((d80_0).map move) =
    run (Fto.Orbit.frame 9) v80_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a80) ((d80_0).map move) k =
      run (Fto.Orbit.frame 9) v80_0 k := by decide +kernel
  exact h k

def v80_1 : List Move := ([4,15,11,9,13,7,9,3,11,4,2,9,0,10] : List Nat).map (Fin.ofNat 16)
def d80_1 : List Shift := ([3,4,2,5,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq80_1 : run (run (Fto.Orbit.frame 9) a80) ((d80_1).map move) =
    run (Fto.Orbit.frame 9) v80_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a80) ((d80_1).map move) k =
      run (Fto.Orbit.frame 9) v80_1 k := by decide +kernel
  exact h k
def ds80 : List (List Shift) := [d80_0,d80_1]
theorem clear80 : clearsList ds80 := by unfold clearsList; decide +kernel
theorem valid80 (d : List Shift) (hd : d ∈ ds80) :
    within (run (run (Fto.Orbit.frame 9) a80) (d.map move)) 14 := by
  simp only [ds80,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq80_0]
    exact frameBound 9 v80_0 14 (by decide)
  · rw [eq80_1]
    exact frameBound 9 v80_1 14 (by decide)
theorem covered80 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a80) (w.map move)) 23 :=
  weightedList ds80 (frameBound 9 a80 13 (by decide)) (valid80) clear80 w
def a81 : List Move := ([12,11,15,9,13,7,9,10,4,9,0,15,8] : List Nat).map (Fin.ofNat 16)

def v81_0 : List Move := ([12,11,15,9,13,7,9,10,4,9,15,5,2,13] : List Nat).map (Fin.ofNat 16)
def d81_0 : List Shift := ([3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq81_0 : run (run (Fto.Orbit.frame 9) a81) ((d81_0).map move) =
    run (Fto.Orbit.frame 9) v81_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a81) ((d81_0).map move) k =
      run (Fto.Orbit.frame 9) v81_0 k := by decide +kernel
  exact h k

def v81_1 : List Move := ([12,11,15,9,13,7,9,10,4,9,15,5,10,13] : List Nat).map (Fin.ofNat 16)
def d81_1 : List Shift := ([3,6,7] : List Nat).map (Fin.ofNat 8)
theorem eq81_1 : run (run (Fto.Orbit.frame 9) a81) ((d81_1).map move) =
    run (Fto.Orbit.frame 9) v81_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a81) ((d81_1).map move) k =
      run (Fto.Orbit.frame 9) v81_1 k := by decide +kernel
  exact h k
def ds81 : List (List Shift) := [d81_0,d81_1]
theorem clear81 : clearsList ds81 := by unfold clearsList; decide +kernel
theorem valid81 (d : List Shift) (hd : d ∈ ds81) :
    within (run (run (Fto.Orbit.frame 9) a81) (d.map move)) 14 := by
  simp only [ds81,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq81_0]
    exact frameBound 9 v81_0 14 (by decide)
  · rw [eq81_1]
    exact frameBound 9 v81_1 14 (by decide)
theorem covered81 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a81) (w.map move)) 23 :=
  weightedList ds81 (frameBound 9 a81 13 (by decide)) (valid81) clear81 w
def a82 : List Move := ([13,3,4,9,3,4,7,8,5,3,8,10,10] : List Nat).map (Fin.ofNat 16)

def v82_0 : List Move := ([13,3,4,9,3,4,7,8,5,3,9,2,13,1] : List Nat).map (Fin.ofNat 16)
def d82_0 : List Shift := ([6,0,5,2,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq82_0 : run (run (Fto.Orbit.frame 9) a82) ((d82_0).map move) =
    run (Fto.Orbit.frame 9) v82_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a82) ((d82_0).map move) k =
      run (Fto.Orbit.frame 9) v82_0 k := by decide +kernel
  exact h k

def v82_1 : List Move := ([13,3,4,9,3,4,7,8,5,3,9,13,1,8] : List Nat).map (Fin.ofNat 16)
def d82_1 : List Shift := ([1,6,5,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq82_1 : run (run (Fto.Orbit.frame 9) a82) ((d82_1).map move) =
    run (Fto.Orbit.frame 9) v82_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a82) ((d82_1).map move) k =
      run (Fto.Orbit.frame 9) v82_1 k := by decide +kernel
  exact h k

def v82_2 : List Move := ([13,3,4,9,3,4,7,8,5,3,13,2,8,1] : List Nat).map (Fin.ofNat 16)
def d82_2 : List Shift := ([6,0,7,2,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq82_2 : run (run (Fto.Orbit.frame 9) a82) ((d82_2).map move) =
    run (Fto.Orbit.frame 9) v82_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a82) ((d82_2).map move) k =
      run (Fto.Orbit.frame 9) v82_2 k := by decide +kernel
  exact h k
def ds82 : List (List Shift) := [d82_0,d82_1,d82_2]
theorem clear82 : clearsList ds82 := by unfold clearsList; decide +kernel
theorem valid82 (d : List Shift) (hd : d ∈ ds82) :
    within (run (run (Fto.Orbit.frame 9) a82) (d.map move)) 14 := by
  simp only [ds82,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl
  · rw [eq82_0]
    exact frameBound 9 v82_0 14 (by decide)
  · rw [eq82_1]
    exact frameBound 9 v82_1 14 (by decide)
  · rw [eq82_2]
    exact frameBound 9 v82_2 14 (by decide)
theorem covered82 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a82) (w.map move)) 23 :=
  weightedList ds82 (frameBound 9 a82 13 (by decide)) (valid82) clear82 w
def a83 : List Move := ([14,0,2,12,9,11,1,8,12,5,9,13,13] : List Nat).map (Fin.ofNat 16)

def v83_0 : List Move := ([14,0,2,12,9,11,1,8,12,5,8,10,0,9] : List Nat).map (Fin.ofNat 16)
def d83_0 : List Shift := ([0,7,4,1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq83_0 : run (run (Fto.Orbit.frame 9) a83) ((d83_0).map move) =
    run (Fto.Orbit.frame 9) v83_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a83) ((d83_0).map move) k =
      run (Fto.Orbit.frame 9) v83_0 k := by decide +kernel
  exact h k

def v83_1 : List Move := ([14,0,2,12,9,11,1,8,12,5,10,0,9,2] : List Nat).map (Fin.ofNat 16)
def d83_1 : List Shift := ([7,1,6,0,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq83_1 : run (run (Fto.Orbit.frame 9) a83) ((d83_1).map move) =
    run (Fto.Orbit.frame 9) v83_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a83) ((d83_1).map move) k =
      run (Fto.Orbit.frame 9) v83_1 k := by decide +kernel
  exact h k
def ds83 : List (List Shift) := [d83_0,d83_1]
theorem clear83 : clearsList ds83 := by unfold clearsList; decide +kernel
theorem valid83 (d : List Shift) (hd : d ∈ ds83) :
    within (run (run (Fto.Orbit.frame 9) a83) (d.map move)) 14 := by
  simp only [ds83,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq83_0]
    exact frameBound 9 v83_0 14 (by decide)
  · rw [eq83_1]
    exact frameBound 9 v83_1 14 (by decide)
theorem covered83 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a83) (w.map move)) 23 :=
  weightedList ds83 (frameBound 9 a83 13 (by decide)) (valid83) clear83 w
def a84 : List Move := ([14,1,10,4,0,12,10,12,1,12,1,5,5] : List Nat).map (Fin.ofNat 16)

def v84_0 : List Move := ([14,1,10,4,0,12,10,12,1,12,0,10,1,8] : List Nat).map (Fin.ofNat 16)
def d84_0 : List Shift := ([3,5,0,6,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq84_0 : run (run (Fto.Orbit.frame 9) a84) ((d84_0).map move) =
    run (Fto.Orbit.frame 9) v84_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a84) ((d84_0).map move) k =
      run (Fto.Orbit.frame 9) v84_0 k := by decide +kernel
  exact h k

def v84_1 : List Move := ([14,1,10,4,0,12,10,12,1,12,0,13,1,10] : List Nat).map (Fin.ofNat 16)
def d84_1 : List Shift := ([3,5,0,7,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq84_1 : run (run (Fto.Orbit.frame 9) a84) ((d84_1).map move) =
    run (Fto.Orbit.frame 9) v84_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a84) ((d84_1).map move) k =
      run (Fto.Orbit.frame 9) v84_1 k := by decide +kernel
  exact h k

def v84_2 : List Move := ([14,1,10,4,0,12,10,12,1,12,10,1,13,8] : List Nat).map (Fin.ofNat 16)
def d84_2 : List Shift := ([5,6,1,7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq84_2 : run (run (Fto.Orbit.frame 9) a84) ((d84_2).map move) =
    run (Fto.Orbit.frame 9) v84_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a84) ((d84_2).map move) k =
      run (Fto.Orbit.frame 9) v84_2 k := by decide +kernel
  exact h k

def v84_3 : List Move := ([14,1,10,4,0,12,10,12,1,12,13,0,10,8] : List Nat).map (Fin.ofNat 16)
def d84_3 : List Shift := ([5,0,7,6,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq84_3 : run (run (Fto.Orbit.frame 9) a84) ((d84_3).map move) =
    run (Fto.Orbit.frame 9) v84_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a84) ((d84_3).map move) k =
      run (Fto.Orbit.frame 9) v84_3 k := by decide +kernel
  exact h k
def ds84 : List (List Shift) := [d84_0,d84_1,d84_2,d84_3]
theorem clear84 : clearsList ds84 := by unfold clearsList; decide +kernel
theorem valid84 (d : List Shift) (hd : d ∈ ds84) :
    within (run (run (Fto.Orbit.frame 9) a84) (d.map move)) 14 := by
  simp only [ds84,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq84_0]
    exact frameBound 9 v84_0 14 (by decide)
  · rw [eq84_1]
    exact frameBound 9 v84_1 14 (by decide)
  · rw [eq84_2]
    exact frameBound 9 v84_2 14 (by decide)
  · rw [eq84_3]
    exact frameBound 9 v84_3 14 (by decide)
theorem covered84 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a84) (w.map move)) 23 :=
  weightedList ds84 (frameBound 9 a84 13 (by decide)) (valid84) clear84 w
def a85 : List Move := ([14,8,7,1,7,8,1,13,14,7,9,8,8] : List Nat).map (Fin.ofNat 16)

def v85_0 : List Move := ([14,8,7,1,7,8,1,13,14,7,10,13,2,9] : List Nat).map (Fin.ofNat 16)
def d85_0 : List Shift := ([4,1,6,7,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq85_0 : run (run (Fto.Orbit.frame 9) a85) ((d85_0).map move) =
    run (Fto.Orbit.frame 9) v85_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a85) ((d85_0).map move) k =
      run (Fto.Orbit.frame 9) v85_0 k := by decide +kernel
  exact h k

def v85_1 : List Move := ([14,8,7,1,7,8,1,13,14,7,13,2,9,5] : List Nat).map (Fin.ofNat 16)
def d85_1 : List Shift := ([4,1,7,2,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq85_1 : run (run (Fto.Orbit.frame 9) a85) ((d85_1).map move) =
    run (Fto.Orbit.frame 9) v85_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a85) ((d85_1).map move) k =
      run (Fto.Orbit.frame 9) v85_1 k := by decide +kernel
  exact h k
def ds85 : List (List Shift) := [d85_0,d85_1]
theorem clear85 : clearsList ds85 := by unfold clearsList; decide +kernel
theorem valid85 (d : List Shift) (hd : d ∈ ds85) :
    within (run (run (Fto.Orbit.frame 9) a85) (d.map move)) 14 := by
  simp only [ds85,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq85_0]
    exact frameBound 9 v85_0 14 (by decide)
  · rw [eq85_1]
    exact frameBound 9 v85_1 14 (by decide)
theorem covered85 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a85) (w.map move)) 23 :=
  weightedList ds85 (frameBound 9 a85 13 (by decide)) (valid85) clear85 w
def a86 : List Move := ([14,10,0,11,12,14,2,1,6,4,10,13,13] : List Nat).map (Fin.ofNat 16)

def v86_0 : List Move := ([14,10,0,11,12,14,2,1,6,4,1,10,5,0] : List Nat).map (Fin.ofNat 16)
def d86_0 : List Shift := ([2,1,6,3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq86_0 : run (run (Fto.Orbit.frame 9) a86) ((d86_0).map move) =
    run (Fto.Orbit.frame 9) v86_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a86) ((d86_0).map move) k =
      run (Fto.Orbit.frame 9) v86_0 k := by decide +kernel
  exact h k

def v86_1 : List Move := ([14,10,0,11,12,14,2,1,6,4,8,1,10,0] : List Nat).map (Fin.ofNat 16)
def d86_1 : List Shift := ([7,2,4,1,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq86_1 : run (run (Fto.Orbit.frame 9) a86) ((d86_1).map move) =
    run (Fto.Orbit.frame 9) v86_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a86) ((d86_1).map move) k =
      run (Fto.Orbit.frame 9) v86_1 k := by decide +kernel
  exact h k

def v86_2 : List Move := ([14,10,0,11,12,14,2,1,6,4,9,8,1,10] : List Nat).map (Fin.ofNat 16)
def d86_2 : List Shift := ([1,7,5,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq86_2 : run (run (Fto.Orbit.frame 9) a86) ((d86_2).map move) =
    run (Fto.Orbit.frame 9) v86_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a86) ((d86_2).map move) k =
      run (Fto.Orbit.frame 9) v86_2 k := by decide +kernel
  exact h k

def v86_3 : List Move := ([14,10,0,11,12,14,2,1,6,4,9,10,5,8] : List Nat).map (Fin.ofNat 16)
def d86_3 : List Shift := ([2,7,5,3,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq86_3 : run (run (Fto.Orbit.frame 9) a86) ((d86_3).map move) =
    run (Fto.Orbit.frame 9) v86_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a86) ((d86_3).map move) k =
      run (Fto.Orbit.frame 9) v86_3 k := by decide +kernel
  exact h k
def ds86 : List (List Shift) := [d86_0,d86_1,d86_2,d86_3]
theorem clear86 : clearsList ds86 := by unfold clearsList; decide +kernel
theorem valid86 (d : List Shift) (hd : d ∈ ds86) :
    within (run (run (Fto.Orbit.frame 9) a86) (d.map move)) 14 := by
  simp only [ds86,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq86_0]
    exact frameBound 9 v86_0 14 (by decide)
  · rw [eq86_1]
    exact frameBound 9 v86_1 14 (by decide)
  · rw [eq86_2]
    exact frameBound 9 v86_2 14 (by decide)
  · rw [eq86_3]
    exact frameBound 9 v86_3 14 (by decide)
theorem covered86 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a86) (w.map move)) 23 :=
  weightedList ds86 (frameBound 9 a86 13 (by decide)) (valid86) clear86 w
def a87 : List Move := ([0,15,4,0,1,8,5,15,4,6,8,9,9] : List Nat).map (Fin.ofNat 16)

def v87_0 : List Move := ([0,15,4,0,1,8,5,15,4,6,5,8,1,2] : List Nat).map (Fin.ofNat 16)
def d87_0 : List Shift := ([0,5,3,1,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq87_0 : run (run (Fto.Orbit.frame 10) a87) ((d87_0).map move) =
    run (Fto.Orbit.frame 10) v87_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a87) ((d87_0).map move) k =
      run (Fto.Orbit.frame 10) v87_0 k := by decide +kernel
  exact h k

def v87_1 : List Move := ([0,15,4,0,1,8,5,15,4,6,10,5,8,2] : List Nat).map (Fin.ofNat 16)
def d87_1 : List Shift := ([5,0,6,3,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq87_1 : run (run (Fto.Orbit.frame 10) a87) ((d87_1).map move) =
    run (Fto.Orbit.frame 10) v87_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a87) ((d87_1).map move) k =
      run (Fto.Orbit.frame 10) v87_1 k := by decide +kernel
  exact h k
def ds87 : List (List Shift) := [d87_0,d87_1]
theorem clear87 : clearsList ds87 := by unfold clearsList; decide +kernel
theorem valid87 (d : List Shift) (hd : d ∈ ds87) :
    within (run (run (Fto.Orbit.frame 10) a87) (d.map move)) 14 := by
  simp only [ds87,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq87_0]
    exact frameBound 10 v87_0 14 (by decide)
  · rw [eq87_1]
    exact frameBound 10 v87_1 14 (by decide)
theorem covered87 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) a87) (w.map move)) 23 :=
  weightedList ds87 (frameBound 10 a87 13 (by decide)) (valid87) clear87 w
def a88 : List Move := ([1,2,15,3,0,14,9,7,5,15,5,4,5] : List Nat).map (Fin.ofNat 16)

def v88_0 : List Move := ([1,2,15,3,0,14,9,7,5,15,4,5,0,5] : List Nat).map (Fin.ofNat 16)
def d88_0 : List Shift := ([7,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq88_0 : run (run (Fto.Orbit.frame 10) a88) ((d88_0).map move) =
    run (Fto.Orbit.frame 10) v88_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a88) ((d88_0).map move) k =
      run (Fto.Orbit.frame 10) v88_0 k := by decide +kernel
  exact h k

def v88_1 : List Move := ([1,2,15,3,0,14,9,7,5,15,4,5,8,5] : List Nat).map (Fin.ofNat 16)
def d88_1 : List Shift := ([7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq88_1 : run (run (Fto.Orbit.frame 10) a88) ((d88_1).map move) =
    run (Fto.Orbit.frame 10) v88_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a88) ((d88_1).map move) k =
      run (Fto.Orbit.frame 10) v88_1 k := by decide +kernel
  exact h k
def ds88 : List (List Shift) := [d88_0,d88_1]
theorem clear88 : clearsList ds88 := by unfold clearsList; decide +kernel
theorem valid88 (d : List Shift) (hd : d ∈ ds88) :
    within (run (run (Fto.Orbit.frame 10) a88) (d.map move)) 14 := by
  simp only [ds88,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq88_0]
    exact frameBound 10 v88_0 14 (by decide)
  · rw [eq88_1]
    exact frameBound 10 v88_1 14 (by decide)
theorem covered88 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) a88) (w.map move)) 23 :=
  weightedList ds88 (frameBound 10 a88 13 (by decide)) (valid88) clear88 w
def a89 : List Move := ([3,7,1,0,14,2,8,6,6,0,1,2,2] : List Nat).map (Fin.ofNat 16)

def v89_0 : List Move := ([3,7,1,0,14,2,8,6,6,0,0,1,10,5] : List Nat).map (Fin.ofNat 16)
def d89_0 : List Shift := ([5,2,0,6,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq89_0 : run (run (Fto.Orbit.frame 10) a89) ((d89_0).map move) =
    run (Fto.Orbit.frame 10) v89_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a89) ((d89_0).map move) k =
      run (Fto.Orbit.frame 10) v89_0 k := by decide +kernel
  exact h k

def v89_1 : List Move := ([3,7,1,0,14,2,8,6,6,0,0,10,5,8] : List Nat).map (Fin.ofNat 16)
def d89_1 : List Shift := ([2,5,0,6,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq89_1 : run (run (Fto.Orbit.frame 10) a89) ((d89_1).map move) =
    run (Fto.Orbit.frame 10) v89_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a89) ((d89_1).map move) k =
      run (Fto.Orbit.frame 10) v89_1 k := by decide +kernel
  exact h k

def v89_2 : List Move := ([3,7,1,0,14,2,8,6,6,0,8,1,10,13] : List Nat).map (Fin.ofNat 16)
def d89_2 : List Shift := ([5,4,1,6,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq89_2 : run (run (Fto.Orbit.frame 10) a89) ((d89_2).map move) =
    run (Fto.Orbit.frame 10) v89_2 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a89) ((d89_2).map move) k =
      run (Fto.Orbit.frame 10) v89_2 k := by decide +kernel
  exact h k

def v89_3 : List Move := ([3,7,1,0,14,2,8,6,6,0,10,5,8,13] : List Nat).map (Fin.ofNat 16)
def d89_3 : List Shift := ([5,6,3,4,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq89_3 : run (run (Fto.Orbit.frame 10) a89) ((d89_3).map move) =
    run (Fto.Orbit.frame 10) v89_3 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a89) ((d89_3).map move) k =
      run (Fto.Orbit.frame 10) v89_3 k := by decide +kernel
  exact h k
def ds89 : List (List Shift) := [d89_0,d89_1,d89_2,d89_3]
theorem clear89 : clearsList ds89 := by unfold clearsList; decide +kernel
theorem valid89 (d : List Shift) (hd : d ∈ ds89) :
    within (run (run (Fto.Orbit.frame 10) a89) (d.map move)) 14 := by
  simp only [ds89,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl | rfl | rfl
  · rw [eq89_0]
    exact frameBound 10 v89_0 14 (by decide)
  · rw [eq89_1]
    exact frameBound 10 v89_1 14 (by decide)
  · rw [eq89_2]
    exact frameBound 10 v89_2 14 (by decide)
  · rw [eq89_3]
    exact frameBound 10 v89_3 14 (by decide)
theorem covered89 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) a89) (w.map move)) 23 :=
  weightedList ds89 (frameBound 10 a89 13 (by decide)) (valid89) clear89 w
def a90 : List Move := ([7,1,2,1,6,3,9,6,0,4,1,0,0] : List Nat).map (Fin.ofNat 16)

def v90_0 : List Move := ([7,1,2,1,6,3,9,6,0,4,5,1,8,2] : List Nat).map (Fin.ofNat 16)
def d90_0 : List Shift := ([0,5,3,1,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq90_0 : run (run (Fto.Orbit.frame 10) a90) ((d90_0).map move) =
    run (Fto.Orbit.frame 10) v90_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a90) ((d90_0).map move) k =
      run (Fto.Orbit.frame 10) v90_0 k := by decide +kernel
  exact h k

def v90_1 : List Move := ([7,1,2,1,6,3,9,6,0,4,5,8,2,13] : List Nat).map (Fin.ofNat 16)
def d90_1 : List Shift := ([0,5,3,4,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq90_1 : run (run (Fto.Orbit.frame 10) a90) ((d90_1).map move) =
    run (Fto.Orbit.frame 10) v90_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a90) ((d90_1).map move) k =
      run (Fto.Orbit.frame 10) v90_1 k := by decide +kernel
  exact h k
def ds90 : List (List Shift) := [d90_0,d90_1]
theorem clear90 : clearsList ds90 := by unfold clearsList; decide +kernel
theorem valid90 (d : List Shift) (hd : d ∈ ds90) :
    within (run (run (Fto.Orbit.frame 10) a90) (d.map move)) 14 := by
  simp only [ds90,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq90_0]
    exact frameBound 10 v90_0 14 (by decide)
  · rw [eq90_1]
    exact frameBound 10 v90_1 14 (by decide)
theorem covered90 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) a90) (w.map move)) 23 :=
  weightedList ds90 (frameBound 10 a90 13 (by decide)) (valid90) clear90 w
def a91 : List Move := ([7,10,15,1,0,14,3,13,3,14,4,4,5] : List Nat).map (Fin.ofNat 16)

def v91_0 : List Move := ([7,10,15,1,0,14,3,13,3,14,12,13,0,13] : List Nat).map (Fin.ofNat 16)
def d91_0 : List Shift := ([3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq91_0 : run (run (Fto.Orbit.frame 10) a91) ((d91_0).map move) =
    run (Fto.Orbit.frame 10) v91_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a91) ((d91_0).map move) k =
      run (Fto.Orbit.frame 10) v91_0 k := by decide +kernel
  exact h k

def v91_1 : List Move := ([7,10,15,1,0,14,3,13,3,14,12,13,8,13] : List Nat).map (Fin.ofNat 16)
def d91_1 : List Shift := ([3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq91_1 : run (run (Fto.Orbit.frame 10) a91) ((d91_1).map move) =
    run (Fto.Orbit.frame 10) v91_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a91) ((d91_1).map move) k =
      run (Fto.Orbit.frame 10) v91_1 k := by decide +kernel
  exact h k
def ds91 : List (List Shift) := [d91_0,d91_1]
theorem clear91 : clearsList ds91 := by unfold clearsList; decide +kernel
theorem valid91 (d : List Shift) (hd : d ∈ ds91) :
    within (run (run (Fto.Orbit.frame 10) a91) (d.map move)) 14 := by
  simp only [ds91,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq91_0]
    exact frameBound 10 v91_0 14 (by decide)
  · rw [eq91_1]
    exact frameBound 10 v91_1 14 (by decide)
theorem covered91 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) a91) (w.map move)) 23 :=
  weightedList ds91 (frameBound 10 a91 13 (by decide)) (valid91) clear91 w
def a92 : List Move := ([9,14,13,6,10,14,8,11,13,2,13,9,9] : List Nat).map (Fin.ofNat 16)

def v92_0 : List Move := ([9,14,13,6,10,14,8,11,13,2,2,13,1,0] : List Nat).map (Fin.ofNat 16)
def d92_0 : List Shift := ([5,3,2,7,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq92_0 : run (run (Fto.Orbit.frame 11) a92) ((d92_0).map move) =
    run (Fto.Orbit.frame 11) v92_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 11) a92) ((d92_0).map move) k =
      run (Fto.Orbit.frame 11) v92_0 k := by decide +kernel
  exact h k

def v92_1 : List Move := ([9,14,13,6,10,14,8,11,13,2,8,2,13,0] : List Nat).map (Fin.ofNat 16)
def d92_1 : List Shift := ([5,3,4,2,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq92_1 : run (run (Fto.Orbit.frame 11) a92) ((d92_1).map move) =
    run (Fto.Orbit.frame 11) v92_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 11) a92) ((d92_1).map move) k =
      run (Fto.Orbit.frame 11) v92_1 k := by decide +kernel
  exact h k
def ds92 : List (List Shift) := [d92_0,d92_1]
theorem clear92 : clearsList ds92 := by unfold clearsList; decide +kernel
theorem valid92 (d : List Shift) (hd : d ∈ ds92) :
    within (run (run (Fto.Orbit.frame 11) a92) (d.map move)) 14 := by
  simp only [ds92,List.mem_cons,List.not_mem_nil,or_false] at hd
  rcases hd with rfl | rfl
  · rw [eq92_0]
    exact frameBound 11 v92_0 14 (by decide)
  · rw [eq92_1]
    exact frameBound 11 v92_1 14 (by decide)
theorem covered92 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) a92) (w.map move)) 23 :=
  weightedList ds92 (frameBound 11 a92 13 (by decide)) (valid92) clear92 w

end Fto.Lower.WeightedListConcrete
