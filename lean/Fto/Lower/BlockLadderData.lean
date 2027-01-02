import Fto.Lower.BlockLadder
namespace Fto.Lower.BlockLadder
set_option maxHeartbeats 6000000
set_option maxRecDepth 4096

def paths0 (i : Fin 12) : List (Fin 12) := (#[[], [2], [4], [5], [7], [10], [0, 2], [0, 5], [1, 4], [1, 10], [6, 4], [2, 1, 10]] : Array (List (Fin 12)))[i.val]!
def target0 (i : Fin 12) : Fin 12 := (#[0, 7, 2, 11, 5, 9, 4, 6, 10, 3, 8, 1] : Array (Fin 12))[i.val]!

def paths2 (i : Fin 10) : List (Fin 12) := (#[[], [1], [6], [0, 1], [2, 4], [3, 1], [11, 6], [0, 2, 4], [2, 3, 4], [2, 8, 9]] : Array (List (Fin 12)))[i.val]!
def target2 (i : Fin 10) : Fin 12 := (#[2, 10, 8, 7, 5, 4, 6, 11, 3, 9] : Array (Fin 12))[i.val]!

def paths4 (i : Fin 8) : List (Fin 12) := (#[[], [0], [3], [11], [1, 0, 6], [4, 1, 7], [0, 4, 1, 7], [1, 3, 6, 11]] : Array (List (Fin 12)))[i.val]!
def target4 (i : Fin 8) : Fin 12 := (#[4, 10, 7, 9, 8, 11, 6, 5] : Array (Fin 12))[i.val]!

def paths6 (i : Fin 6) : List (Fin 12) := (#[[], [0, 8], [11, 3], [2, 5, 9], [9, 6, 2], [0, 6, 8, 1]] : Array (List (Fin 12)))[i.val]!
def target6 (i : Fin 6) : Fin 12 := (#[6, 8, 11, 10, 9, 7] : Array (Fin 12))[i.val]!

def paths8 (i : Fin 2) : List (Fin 12) := (#[[], [0, 8, 9, 1, 2]] : Array (List (Fin 12)))[i.val]!
def target8 (i : Fin 2) : Fin 12 := (#[8, 9] : Array (Fin 12))[i.val]!
theorem stageEnd : Bank 1 [8, 6, 4, 2, 0] := one _

theorem stage8 : Bank 2 [6, 4, 2, 0] := by
  exact extend (probe:=8) (paths8) (target8) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stageEnd

theorem stage6 : Bank 12 [4, 2, 0] := by
  exact extend (probe:=6) (paths6) (target6) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage8

theorem stage4 : Bank 96 [2, 0] := by
  exact extend (probe:=4) (paths4) (target4) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage6

theorem stage2 : Bank 960 [0] := by
  exact extend (probe:=2) (paths2) (target2) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage4

theorem stage0 : Bank 11520 [] := by
  exact extend (probe:=0) (paths0) (target0) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage2

#print axioms stage0
end Fto.Lower.BlockLadder
