import Fto.Lower.GlobalCheckerWeighted
namespace Fto.Lower.WeightedMultiConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerWeighted
set_option maxHeartbeats 2000000000
def a0 : List Move := ([10,7,10,15,2,1,4,15,4,10,13,11,2] : List Nat).map (Fin.ofNat 16)

def v0_0 : List Move := ([10,7,10,15,2,1,4,15,4,10,13,11,0,2] : List Nat).map (Fin.ofNat 16)
def d0_0 : List Shift := ([6,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq0_0 : run (run (Fto.Orbit.frame 0) a0) ((d0_0).map move) =
    run (Fto.Orbit.frame 0) v0_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a0) ((d0_0).map move) k =
      run (Fto.Orbit.frame 0) v0_0 k := by decide +kernel
  exact h k

def v0_1 : List Move := ([10,7,10,15,2,1,4,15,4,10,13,11,8,2] : List Nat).map (Fin.ofNat 16)
def d0_1 : List Shift := ([6,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq0_1 : run (run (Fto.Orbit.frame 0) a0) ((d0_1).map move) =
    run (Fto.Orbit.frame 0) v0_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a0) ((d0_1).map move) k =
      run (Fto.Orbit.frame 0) v0_1 k := by decide +kernel
  exact h k

theorem clear0 : clearsTwo d0_0 d0_1 := by unfold clearsTwo; decide +kernel
theorem covered0 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a0) (w.map move)) 23 :=
  alignedTwo 0 0 0 a0 v0_0 v0_1 d0_0 d0_1 w
    (by decide) (by decide) (by decide) eq0_0 eq0_1 clear0
def a1 : List Move := ([12,1,2,4,15,2,12,5,1,10,5,7,0] : List Nat).map (Fin.ofNat 16)

def v1_0 : List Move := ([12,1,2,4,15,2,12,5,1,10,5,7,5,0] : List Nat).map (Fin.ofNat 16)
def d1_0 : List Shift := ([4,3,0] : List Nat).map (Fin.ofNat 8)
theorem eq1_0 : run (run (Fto.Orbit.frame 0) a1) ((d1_0).map move) =
    run (Fto.Orbit.frame 0) v1_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a1) ((d1_0).map move) k =
      run (Fto.Orbit.frame 0) v1_0 k := by decide +kernel
  exact h k

def v1_1 : List Move := ([12,1,2,4,15,2,12,5,1,10,5,7,13,0] : List Nat).map (Fin.ofNat 16)
def d1_1 : List Shift := ([4,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq1_1 : run (run (Fto.Orbit.frame 0) a1) ((d1_1).map move) =
    run (Fto.Orbit.frame 0) v1_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a1) ((d1_1).map move) k =
      run (Fto.Orbit.frame 0) v1_1 k := by decide +kernel
  exact h k

theorem clear1 : clearsTwo d1_0 d1_1 := by unfold clearsTwo; decide +kernel
theorem covered1 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a1) (w.map move)) 23 :=
  alignedTwo 0 0 0 a1 v1_0 v1_1 d1_0 d1_1 w
    (by decide) (by decide) (by decide) eq1_0 eq1_1 clear1
def a2 : List Move := ([13,10,14,4,11,8,4,6,5,0,13,8,8] : List Nat).map (Fin.ofNat 16)

def v2_0 : List Move := ([13,10,14,4,11,8,4,6,5,0,13,8,1,8] : List Nat).map (Fin.ofNat 16)
def d2_0 : List Shift := ([0,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq2_0 : run (run (Fto.Orbit.frame 0) a2) ((d2_0).map move) =
    run (Fto.Orbit.frame 0) v2_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a2) ((d2_0).map move) k =
      run (Fto.Orbit.frame 0) v2_0 k := by decide +kernel
  exact h k

def v2_1 : List Move := ([13,10,14,4,11,8,4,6,5,0,13,8,9,8] : List Nat).map (Fin.ofNat 16)
def d2_1 : List Shift := ([0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq2_1 : run (run (Fto.Orbit.frame 0) a2) ((d2_1).map move) =
    run (Fto.Orbit.frame 0) v2_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 0) a2) ((d2_1).map move) k =
      run (Fto.Orbit.frame 0) v2_1 k := by decide +kernel
  exact h k

theorem clear2 : clearsTwo d2_0 d2_1 := by unfold clearsTwo; decide +kernel
theorem covered2 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) a2) (w.map move)) 23 :=
  alignedTwo 0 0 0 a2 v2_0 v2_1 d2_0 d2_1 w
    (by decide) (by decide) (by decide) eq2_0 eq2_1 clear2
def a3 : List Move := ([1,4,11,6,15,0,13,11,12,8,4,6,1] : List Nat).map (Fin.ofNat 16)

def v3_0 : List Move := ([1,4,11,6,15,0,13,11,12,8,4,6,2,1] : List Nat).map (Fin.ofNat 16)
def d3_0 : List Shift := ([5,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq3_0 : run (run (Fto.Orbit.frame 1) a3) ((d3_0).map move) =
    run (Fto.Orbit.frame 1) v3_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a3) ((d3_0).map move) k =
      run (Fto.Orbit.frame 1) v3_0 k := by decide +kernel
  exact h k

def v3_1 : List Move := ([1,4,11,6,15,0,13,11,12,8,4,6,10,1] : List Nat).map (Fin.ofNat 16)
def d3_1 : List Shift := ([5,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq3_1 : run (run (Fto.Orbit.frame 1) a3) ((d3_1).map move) =
    run (Fto.Orbit.frame 1) v3_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 1) a3) ((d3_1).map move) k =
      run (Fto.Orbit.frame 1) v3_1 k := by decide +kernel
  exact h k

theorem clear3 : clearsTwo d3_0 d3_1 := by unfold clearsTwo; decide +kernel
theorem covered3 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) a3) (w.map move)) 23 :=
  alignedTwo 1 1 1 a3 v3_0 v3_1 d3_0 d3_1 w
    (by decide) (by decide) (by decide) eq3_0 eq3_1 clear3
def a4 : List Move := ([2,5,14,8,12,2,8,5,13,9,3,13,13] : List Nat).map (Fin.ofNat 16)

def v4_0 : List Move := ([2,5,14,8,12,2,8,5,13,9,3,13,0,13] : List Nat).map (Fin.ofNat 16)
def d4_0 : List Shift := ([3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq4_0 : run (run (Fto.Orbit.frame 2) a4) ((d4_0).map move) =
    run (Fto.Orbit.frame 2) v4_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a4) ((d4_0).map move) k =
      run (Fto.Orbit.frame 2) v4_0 k := by decide +kernel
  exact h k

def v4_1 : List Move := ([2,5,14,8,12,2,8,5,13,9,3,13,8,13] : List Nat).map (Fin.ofNat 16)
def d4_1 : List Shift := ([3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq4_1 : run (run (Fto.Orbit.frame 2) a4) ((d4_1).map move) =
    run (Fto.Orbit.frame 2) v4_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a4) ((d4_1).map move) k =
      run (Fto.Orbit.frame 2) v4_1 k := by decide +kernel
  exact h k

theorem clear4 : clearsTwo d4_0 d4_1 := by unfold clearsTwo; decide +kernel
theorem covered4 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a4) (w.map move)) 23 :=
  alignedTwo 2 2 2 a4 v4_0 v4_1 d4_0 d4_1 w
    (by decide) (by decide) (by decide) eq4_0 eq4_1 clear4
def a5 : List Move := ([2,7,8,13,15,4,3,6,7,3,15,10,10] : List Nat).map (Fin.ofNat 16)

def v5_0 : List Move := ([2,7,8,13,15,4,3,6,7,3,15,10,0,10] : List Nat).map (Fin.ofNat 16)
def d5_0 : List Shift := ([2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq5_0 : run (run (Fto.Orbit.frame 2) a5) ((d5_0).map move) =
    run (Fto.Orbit.frame 2) v5_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a5) ((d5_0).map move) k =
      run (Fto.Orbit.frame 2) v5_0 k := by decide +kernel
  exact h k

def v5_1 : List Move := ([2,7,8,13,15,4,3,6,7,3,15,10,8,10] : List Nat).map (Fin.ofNat 16)
def d5_1 : List Shift := ([2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq5_1 : run (run (Fto.Orbit.frame 2) a5) ((d5_1).map move) =
    run (Fto.Orbit.frame 2) v5_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a5) ((d5_1).map move) k =
      run (Fto.Orbit.frame 2) v5_1 k := by decide +kernel
  exact h k

theorem clear5 : clearsTwo d5_0 d5_1 := by unfold clearsTwo; decide +kernel
theorem covered5 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a5) (w.map move)) 23 :=
  alignedTwo 2 2 2 a5 v5_0 v5_1 d5_0 d5_1 w
    (by decide) (by decide) (by decide) eq5_0 eq5_1 clear5
def a6 : List Move := ([10,8,10,1,7,13,15,9,6,4,7,10,10] : List Nat).map (Fin.ofNat 16)

def v6_0 : List Move := ([10,8,10,1,7,13,15,9,6,4,7,10,0,10] : List Nat).map (Fin.ofNat 16)
def d6_0 : List Shift := ([2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq6_0 : run (run (Fto.Orbit.frame 2) a6) ((d6_0).map move) =
    run (Fto.Orbit.frame 2) v6_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a6) ((d6_0).map move) k =
      run (Fto.Orbit.frame 2) v6_0 k := by decide +kernel
  exact h k

def v6_1 : List Move := ([10,8,10,1,7,13,15,9,6,4,7,10,8,10] : List Nat).map (Fin.ofNat 16)
def d6_1 : List Shift := ([2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq6_1 : run (run (Fto.Orbit.frame 2) a6) ((d6_1).map move) =
    run (Fto.Orbit.frame 2) v6_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 2) a6) ((d6_1).map move) k =
      run (Fto.Orbit.frame 2) v6_1 k := by decide +kernel
  exact h k

theorem clear6 : clearsTwo d6_0 d6_1 := by unfold clearsTwo; decide +kernel
theorem covered6 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) a6) (w.map move)) 23 :=
  alignedTwo 2 2 2 a6 v6_0 v6_1 d6_0 d6_1 w
    (by decide) (by decide) (by decide) eq6_0 eq6_1 clear6
def a7 : List Move := ([5,2,0,14,10,9,11,15,14,13,2,14,1] : List Nat).map (Fin.ofNat 16)

def v7_0 : List Move := ([5,2,0,14,10,9,11,15,14,13,2,14,5,1] : List Nat).map (Fin.ofNat 16)
def d7_0 : List Shift := ([5,3,1] : List Nat).map (Fin.ofNat 8)
theorem eq7_0 : run (run (Fto.Orbit.frame 3) a7) ((d7_0).map move) =
    run (Fto.Orbit.frame 3) v7_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a7) ((d7_0).map move) k =
      run (Fto.Orbit.frame 3) v7_0 k := by decide +kernel
  exact h k

def v7_1 : List Move := ([5,2,0,14,10,9,11,15,14,13,2,14,13,1] : List Nat).map (Fin.ofNat 16)
def d7_1 : List Shift := ([5,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq7_1 : run (run (Fto.Orbit.frame 3) a7) ((d7_1).map move) =
    run (Fto.Orbit.frame 3) v7_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 3) a7) ((d7_1).map move) k =
      run (Fto.Orbit.frame 3) v7_1 k := by decide +kernel
  exact h k

theorem clear7 : clearsTwo d7_0 d7_1 := by unfold clearsTwo; decide +kernel
theorem covered7 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 3) a7) (w.map move)) 23 :=
  alignedTwo 3 3 3 a7 v7_0 v7_1 d7_0 d7_1 w
    (by decide) (by decide) (by decide) eq7_0 eq7_1 clear7
def a8 : List Move := ([0,6,3,13,8,5,2,14,14,15,2,15,0] : List Nat).map (Fin.ofNat 16)

def v8_0 : List Move := ([0,6,3,13,8,5,2,14,14,15,2,15,2,0] : List Nat).map (Fin.ofNat 16)
def d8_0 : List Shift := ([4,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq8_0 : run (run (Fto.Orbit.frame 4) a8) ((d8_0).map move) =
    run (Fto.Orbit.frame 4) v8_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a8) ((d8_0).map move) k =
      run (Fto.Orbit.frame 4) v8_0 k := by decide +kernel
  exact h k

def v8_1 : List Move := ([0,6,3,13,8,5,2,14,14,15,2,15,10,0] : List Nat).map (Fin.ofNat 16)
def d8_1 : List Shift := ([4,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq8_1 : run (run (Fto.Orbit.frame 4) a8) ((d8_1).map move) =
    run (Fto.Orbit.frame 4) v8_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a8) ((d8_1).map move) k =
      run (Fto.Orbit.frame 4) v8_1 k := by decide +kernel
  exact h k

theorem clear8 : clearsTwo d8_0 d8_1 := by unfold clearsTwo; decide +kernel
theorem covered8 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a8) (w.map move)) 23 :=
  alignedTwo 4 4 4 a8 v8_0 v8_1 d8_0 d8_1 w
    (by decide) (by decide) (by decide) eq8_0 eq8_1 clear8
def a9 : List Move := ([6,11,13,3,13,10,14,12,0,4,11,6,1] : List Nat).map (Fin.ofNat 16)

def v9_0 : List Move := ([6,11,13,3,13,10,14,12,0,4,11,6,0,1] : List Nat).map (Fin.ofNat 16)
def d9_0 : List Shift := ([5,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq9_0 : run (run (Fto.Orbit.frame 4) a9) ((d9_0).map move) =
    run (Fto.Orbit.frame 4) v9_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a9) ((d9_0).map move) k =
      run (Fto.Orbit.frame 4) v9_0 k := by decide +kernel
  exact h k

def v9_1 : List Move := ([6,11,13,3,13,10,14,12,0,4,11,6,8,1] : List Nat).map (Fin.ofNat 16)
def d9_1 : List Shift := ([5,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq9_1 : run (run (Fto.Orbit.frame 4) a9) ((d9_1).map move) =
    run (Fto.Orbit.frame 4) v9_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a9) ((d9_1).map move) k =
      run (Fto.Orbit.frame 4) v9_1 k := by decide +kernel
  exact h k

theorem clear9 : clearsTwo d9_0 d9_1 := by unfold clearsTwo; decide +kernel
theorem covered9 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a9) (w.map move)) 23 :=
  alignedTwo 4 4 4 a9 v9_0 v9_1 d9_0 d9_1 w
    (by decide) (by decide) (by decide) eq9_0 eq9_1 clear9
def a10 : List Move := ([7,5,0,3,5,8,13,3,7,11,1,7,0] : List Nat).map (Fin.ofNat 16)

def v10_0 : List Move := ([7,5,0,3,5,8,13,3,7,11,1,7,2,0] : List Nat).map (Fin.ofNat 16)
def d10_0 : List Shift := ([4,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq10_0 : run (run (Fto.Orbit.frame 4) a10) ((d10_0).map move) =
    run (Fto.Orbit.frame 4) v10_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a10) ((d10_0).map move) k =
      run (Fto.Orbit.frame 4) v10_0 k := by decide +kernel
  exact h k

def v10_1 : List Move := ([7,5,0,3,5,8,13,3,7,11,1,7,10,0] : List Nat).map (Fin.ofNat 16)
def d10_1 : List Shift := ([4,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq10_1 : run (run (Fto.Orbit.frame 4) a10) ((d10_1).map move) =
    run (Fto.Orbit.frame 4) v10_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a10) ((d10_1).map move) k =
      run (Fto.Orbit.frame 4) v10_1 k := by decide +kernel
  exact h k

theorem clear10 : clearsTwo d10_0 d10_1 := by unfold clearsTwo; decide +kernel
theorem covered10 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a10) (w.map move)) 23 :=
  alignedTwo 4 4 4 a10 v10_0 v10_1 d10_0 d10_1 w
    (by decide) (by decide) (by decide) eq10_0 eq10_1 clear10
def a11 : List Move := ([8,3,7,1,12,1,15,13,11,10,9,7,0] : List Nat).map (Fin.ofNat 16)

def v11_0 : List Move := ([8,3,7,1,12,1,15,13,11,10,9,7,1,0] : List Nat).map (Fin.ofNat 16)
def d11_0 : List Shift := ([4,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq11_0 : run (run (Fto.Orbit.frame 4) a11) ((d11_0).map move) =
    run (Fto.Orbit.frame 4) v11_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a11) ((d11_0).map move) k =
      run (Fto.Orbit.frame 4) v11_0 k := by decide +kernel
  exact h k

def v11_1 : List Move := ([8,3,7,1,12,1,15,13,11,10,9,7,9,0] : List Nat).map (Fin.ofNat 16)
def d11_1 : List Shift := ([4,5,0] : List Nat).map (Fin.ofNat 8)
theorem eq11_1 : run (run (Fto.Orbit.frame 4) a11) ((d11_1).map move) =
    run (Fto.Orbit.frame 4) v11_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a11) ((d11_1).map move) k =
      run (Fto.Orbit.frame 4) v11_1 k := by decide +kernel
  exact h k

theorem clear11 : clearsTwo d11_0 d11_1 := by unfold clearsTwo; decide +kernel
theorem covered11 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a11) (w.map move)) 23 :=
  alignedTwo 4 4 4 a11 v11_0 v11_1 d11_0 d11_1 w
    (by decide) (by decide) (by decide) eq11_0 eq11_1 clear11
def a12 : List Move := ([8,14,12,3,1,13,3,4,8,14,3,5,5] : List Nat).map (Fin.ofNat 16)

def v12_0 : List Move := ([8,14,12,3,1,13,3,4,8,14,3,5,0,5] : List Nat).map (Fin.ofNat 16)
def d12_0 : List Shift := ([7,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq12_0 : run (run (Fto.Orbit.frame 4) a12) ((d12_0).map move) =
    run (Fto.Orbit.frame 4) v12_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a12) ((d12_0).map move) k =
      run (Fto.Orbit.frame 4) v12_0 k := by decide +kernel
  exact h k

def v12_1 : List Move := ([8,14,12,3,1,13,3,4,8,14,3,5,8,5] : List Nat).map (Fin.ofNat 16)
def d12_1 : List Shift := ([7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq12_1 : run (run (Fto.Orbit.frame 4) a12) ((d12_1).map move) =
    run (Fto.Orbit.frame 4) v12_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a12) ((d12_1).map move) k =
      run (Fto.Orbit.frame 4) v12_1 k := by decide +kernel
  exact h k

theorem clear12 : clearsTwo d12_0 d12_1 := by unfold clearsTwo; decide +kernel
theorem covered12 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a12) (w.map move)) 23 :=
  alignedTwo 4 4 4 a12 v12_0 v12_1 d12_0 d12_1 w
    (by decide) (by decide) (by decide) eq12_0 eq12_1 clear12
def a13 : List Move := ([11,13,1,2,15,5,12,15,6,4,5,11,2] : List Nat).map (Fin.ofNat 16)

def v13_0 : List Move := ([11,13,1,2,15,5,12,15,6,4,5,11,5,2] : List Nat).map (Fin.ofNat 16)
def d13_0 : List Shift := ([6,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq13_0 : run (run (Fto.Orbit.frame 4) a13) ((d13_0).map move) =
    run (Fto.Orbit.frame 4) v13_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a13) ((d13_0).map move) k =
      run (Fto.Orbit.frame 4) v13_0 k := by decide +kernel
  exact h k

def v13_1 : List Move := ([11,13,1,2,15,5,12,15,6,4,5,11,13,2] : List Nat).map (Fin.ofNat 16)
def d13_1 : List Shift := ([6,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq13_1 : run (run (Fto.Orbit.frame 4) a13) ((d13_1).map move) =
    run (Fto.Orbit.frame 4) v13_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 4) a13) ((d13_1).map move) k =
      run (Fto.Orbit.frame 4) v13_1 k := by decide +kernel
  exact h k

theorem clear13 : clearsTwo d13_0 d13_1 := by unfold clearsTwo; decide +kernel
theorem covered13 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) a13) (w.map move)) 23 :=
  alignedTwo 4 4 4 a13 v13_0 v13_1 d13_0 d13_1 w
    (by decide) (by decide) (by decide) eq13_0 eq13_1 clear13
def a14 : List Move := ([5,0,1,7,2,5,10,11,5,4,11,13,13] : List Nat).map (Fin.ofNat 16)

def v14_0 : List Move := ([5,0,1,7,2,5,10,11,5,4,11,13,0,13] : List Nat).map (Fin.ofNat 16)
def d14_0 : List Shift := ([3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq14_0 : run (run (Fto.Orbit.frame 5) a14) ((d14_0).map move) =
    run (Fto.Orbit.frame 5) v14_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a14) ((d14_0).map move) k =
      run (Fto.Orbit.frame 5) v14_0 k := by decide +kernel
  exact h k

def v14_1 : List Move := ([5,0,1,7,2,5,10,11,5,4,11,13,8,13] : List Nat).map (Fin.ofNat 16)
def d14_1 : List Shift := ([3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq14_1 : run (run (Fto.Orbit.frame 5) a14) ((d14_1).map move) =
    run (Fto.Orbit.frame 5) v14_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a14) ((d14_1).map move) k =
      run (Fto.Orbit.frame 5) v14_1 k := by decide +kernel
  exact h k

theorem clear14 : clearsTwo d14_0 d14_1 := by unfold clearsTwo; decide +kernel
theorem covered14 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) a14) (w.map move)) 23 :=
  alignedTwo 5 5 5 a14 v14_0 v14_1 d14_0 d14_1 w
    (by decide) (by decide) (by decide) eq14_0 eq14_1 clear14
def a15 : List Move := ([10,0,9,15,4,15,12,2,3,12,8,1,1] : List Nat).map (Fin.ofNat 16)

def v15_0 : List Move := ([10,0,9,15,4,15,12,2,3,12,8,1,2,1] : List Nat).map (Fin.ofNat 16)
def d15_0 : List Shift := ([5,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq15_0 : run (run (Fto.Orbit.frame 5) a15) ((d15_0).map move) =
    run (Fto.Orbit.frame 5) v15_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a15) ((d15_0).map move) k =
      run (Fto.Orbit.frame 5) v15_0 k := by decide +kernel
  exact h k

def v15_1 : List Move := ([10,0,9,15,4,15,12,2,3,12,8,1,10,1] : List Nat).map (Fin.ofNat 16)
def d15_1 : List Shift := ([5,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq15_1 : run (run (Fto.Orbit.frame 5) a15) ((d15_1).map move) =
    run (Fto.Orbit.frame 5) v15_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 5) a15) ((d15_1).map move) k =
      run (Fto.Orbit.frame 5) v15_1 k := by decide +kernel
  exact h k

theorem clear15 : clearsTwo d15_0 d15_1 := by unfold clearsTwo; decide +kernel
theorem covered15 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) a15) (w.map move)) 23 :=
  alignedTwo 5 5 5 a15 v15_0 v15_1 d15_0 d15_1 w
    (by decide) (by decide) (by decide) eq15_0 eq15_1 clear15
def a16 : List Move := ([1,12,7,4,9,2,7,9,7,13,4,2,2] : List Nat).map (Fin.ofNat 16)

def v16_0 : List Move := ([1,12,7,4,9,2,7,9,7,13,4,2,0,2] : List Nat).map (Fin.ofNat 16)
def d16_0 : List Shift := ([6,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq16_0 : run (run (Fto.Orbit.frame 6) a16) ((d16_0).map move) =
    run (Fto.Orbit.frame 6) v16_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a16) ((d16_0).map move) k =
      run (Fto.Orbit.frame 6) v16_0 k := by decide +kernel
  exact h k

def v16_1 : List Move := ([1,12,7,4,9,2,7,9,7,13,4,2,8,2] : List Nat).map (Fin.ofNat 16)
def d16_1 : List Shift := ([6,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq16_1 : run (run (Fto.Orbit.frame 6) a16) ((d16_1).map move) =
    run (Fto.Orbit.frame 6) v16_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 6) a16) ((d16_1).map move) k =
      run (Fto.Orbit.frame 6) v16_1 k := by decide +kernel
  exact h k

theorem clear16 : clearsTwo d16_0 d16_1 := by unfold clearsTwo; decide +kernel
theorem covered16 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) a16) (w.map move)) 23 :=
  alignedTwo 6 6 6 a16 v16_0 v16_1 d16_0 d16_1 w
    (by decide) (by decide) (by decide) eq16_0 eq16_1 clear16
def a17 : List Move := ([2,15,8,12,2,9,7,3,2,0,14,2,2] : List Nat).map (Fin.ofNat 16)

def v17_0 : List Move := ([2,15,8,12,2,9,7,3,2,0,14,2,0,2] : List Nat).map (Fin.ofNat 16)
def d17_0 : List Shift := ([6,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq17_0 : run (run (Fto.Orbit.frame 7) a17) ((d17_0).map move) =
    run (Fto.Orbit.frame 7) v17_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a17) ((d17_0).map move) k =
      run (Fto.Orbit.frame 7) v17_0 k := by decide +kernel
  exact h k

def v17_1 : List Move := ([2,15,8,12,2,9,7,3,2,0,14,2,8,2] : List Nat).map (Fin.ofNat 16)
def d17_1 : List Shift := ([6,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq17_1 : run (run (Fto.Orbit.frame 7) a17) ((d17_1).map move) =
    run (Fto.Orbit.frame 7) v17_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a17) ((d17_1).map move) k =
      run (Fto.Orbit.frame 7) v17_1 k := by decide +kernel
  exact h k

theorem clear17 : clearsTwo d17_0 d17_1 := by unfold clearsTwo; decide +kernel
theorem covered17 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) a17) (w.map move)) 23 :=
  alignedTwo 7 7 7 a17 v17_0 v17_1 d17_0 d17_1 w
    (by decide) (by decide) (by decide) eq17_0 eq17_1 clear17
def a18 : List Move := ([3,1,15,13,0,14,13,10,8,1,8,5,5] : List Nat).map (Fin.ofNat 16)

def v18_0 : List Move := ([3,1,15,13,0,14,13,10,8,1,8,5,2,5] : List Nat).map (Fin.ofNat 16)
def d18_0 : List Shift := ([7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq18_0 : run (run (Fto.Orbit.frame 7) a18) ((d18_0).map move) =
    run (Fto.Orbit.frame 7) v18_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a18) ((d18_0).map move) k =
      run (Fto.Orbit.frame 7) v18_0 k := by decide +kernel
  exact h k

def v18_1 : List Move := ([3,1,15,13,0,14,13,10,8,1,8,5,10,5] : List Nat).map (Fin.ofNat 16)
def d18_1 : List Shift := ([7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq18_1 : run (run (Fto.Orbit.frame 7) a18) ((d18_1).map move) =
    run (Fto.Orbit.frame 7) v18_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 7) a18) ((d18_1).map move) k =
      run (Fto.Orbit.frame 7) v18_1 k := by decide +kernel
  exact h k

theorem clear18 : clearsTwo d18_0 d18_1 := by unfold clearsTwo; decide +kernel
theorem covered18 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) a18) (w.map move)) 23 :=
  alignedTwo 7 7 7 a18 v18_0 v18_1 d18_0 d18_1 w
    (by decide) (by decide) (by decide) eq18_0 eq18_1 clear18
def a19 : List Move := ([7,14,7,3,5,2,4,2,11,4,8,4,5] : List Nat).map (Fin.ofNat 16)

def v19_0 : List Move := ([7,14,7,3,5,2,4,2,11,4,8,4,2,5] : List Nat).map (Fin.ofNat 16)
def d19_0 : List Shift := ([7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq19_0 : run (run (Fto.Orbit.frame 9) a19) ((d19_0).map move) =
    run (Fto.Orbit.frame 9) v19_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a19) ((d19_0).map move) k =
      run (Fto.Orbit.frame 9) v19_0 k := by decide +kernel
  exact h k

def v19_1 : List Move := ([7,14,7,3,5,2,4,2,11,4,8,4,10,5] : List Nat).map (Fin.ofNat 16)
def d19_1 : List Shift := ([7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq19_1 : run (run (Fto.Orbit.frame 9) a19) ((d19_1).map move) =
    run (Fto.Orbit.frame 9) v19_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 9) a19) ((d19_1).map move) k =
      run (Fto.Orbit.frame 9) v19_1 k := by decide +kernel
  exact h k

theorem clear19 : clearsTwo d19_0 d19_1 := by unfold clearsTwo; decide +kernel
theorem covered19 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) a19) (w.map move)) 23 :=
  alignedTwo 9 9 9 a19 v19_0 v19_1 d19_0 d19_1 w
    (by decide) (by decide) (by decide) eq19_0 eq19_1 clear19
def a20 : List Move := ([13,9,10,8,4,1,15,3,13,10,8,3,2] : List Nat).map (Fin.ofNat 16)

def v20_0 : List Move := ([13,9,10,8,4,1,15,3,13,10,8,3,5,2] : List Nat).map (Fin.ofNat 16)
def d20_0 : List Shift := ([6,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq20_0 : run (run (Fto.Orbit.frame 10) a20) ((d20_0).map move) =
    run (Fto.Orbit.frame 10) v20_0 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a20) ((d20_0).map move) k =
      run (Fto.Orbit.frame 10) v20_0 k := by decide +kernel
  exact h k

def v20_1 : List Move := ([13,9,10,8,4,1,15,3,13,10,8,3,13,2] : List Nat).map (Fin.ofNat 16)
def d20_1 : List Shift := ([6,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq20_1 : run (run (Fto.Orbit.frame 10) a20) ((d20_1).map move) =
    run (Fto.Orbit.frame 10) v20_1 := by
  funext k
  have h : ∀ k : Site, run (run (Fto.Orbit.frame 10) a20) ((d20_1).map move) k =
      run (Fto.Orbit.frame 10) v20_1 k := by decide +kernel
  exact h k

theorem clear20 : clearsTwo d20_0 d20_1 := by unfold clearsTwo; decide +kernel
theorem covered20 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) a20) (w.map move)) 23 :=
  alignedTwo 10 10 10 a20 v20_0 v20_1 d20_0 d20_1 w
    (by decide) (by decide) (by decide) eq20_0 eq20_1 clear20

end Fto.Lower.WeightedMultiConcrete
