import Fto.Lower.CornerLadder
namespace Fto.Lower.CornerLadder
set_option maxHeartbeats 6000000
set_option maxRecDepth 4096

def paths0 (i : Fin 12) : List (Fin 4) := (#[[], [2], [3], [0, 2], [1, 2], [2, 2], [3, 3], [0, 2, 2], [1, 2, 2], [2, 0, 2], [2, 2, 0, 2], [3, 1, 2, 2]] : Array (List (Fin 4)))[i.val]!
def target0 (i : Fin 12) : Tip := (#[0, 11, 6, 9, 2, 8, 4, 3, 10, 5, 7, 1] : Array Tip)[i.val]!

def paths2 (i : Fin 10) : List (Fin 4) := (#[[], [0], [1], [2, 0, 3], [2, 1, 3], [0, 2, 0, 3], [1, 2, 0, 3], [2, 0, 3, 1], [2, 2, 1, 3, 3], [2, 2, 0, 3, 1, 3]] : Array (List (Fin 4)))[i.val]!
def target2 (i : Fin 10) : Tip := (#[2, 11, 9, 8, 5, 3, 10, 4, 7, 6] : Array Tip)[i.val]!

def paths4 (i : Fin 8) : List (Fin 4) := (#[[], [1, 2, 0, 3, 0], [1, 2, 1, 3, 0], [0, 3, 0, 2, 1, 2], [1, 3, 0, 3, 1, 2], [0, 2, 1, 2, 0, 3, 3], [1, 2, 2, 1, 3, 3, 0], [1, 2, 1, 2, 1, 3, 3, 0]] : Array (List (Fin 4)))[i.val]!
def target4 (i : Fin 8) : Tip := (#[4, 8, 11, 6, 10, 7, 9, 5] : Array Tip)[i.val]!

def paths6 (i : Fin 6) : List (Fin 4) := (#[[], [0, 2, 0, 2, 1, 3, 1, 3], [1, 3, 1, 3, 0, 2, 0, 2], [2, 0, 2, 0, 3, 1, 3, 1], [3, 1, 3, 1, 2, 0, 2, 0], [0, 2, 2, 0, 2, 2, 0, 3, 1, 2, 2, 1, 3]] : Array (List (Fin 4)))[i.val]!
def target6 (i : Fin 6) : Tip := (#[6, 11, 8, 9, 10, 7] : Array Tip)[i.val]!

def paths8 (i : Fin 2) : List (Fin 4) := (#[[], [0, 3, 3, 0, 3, 0, 3, 1, 2, 0, 2, 2]] : Array (List (Fin 4)))[i.val]!
def target8 (i : Fin 2) : Tip := (#[8, 9] : Array Tip)[i.val]!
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
end Fto.Lower.CornerLadder
