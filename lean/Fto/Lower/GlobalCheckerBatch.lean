import Fto.Lower.GlobalCheckerBBridge
import Fto.Lower.FamilyWaveOffsets

/-! Packed replay of aligned entries from fixed solved frames. Each lane
is an independent pair of entry scrambles. -/
namespace Fto.Lower.GlobalCheckerBatch
open Fto.Sliced Fto.Lower.FamilyWaveOffsets Fto.Lower.GlobalCheckerBBridge
open Fto.Lower.GlobalCheckerCornerCriterion Fto.Algebra

def root (n : Nat) (r : Fin 12) : Rows :=
  fun j => ones n * Fto.Orbit.frame r (Fin.ofNat 60 j)

theorem frameBound : ∀ (r : Fin 12) (i : Site), Fto.Orbit.frame r i < 256 := by
  decide +kernel

theorem rootLane {n : Nat} (r : Fin 12) (i : Fin n) :
    lane (root n r) i.val = Fto.Orbit.frame r := by
  funext j
  change byte (ones n * Fto.Orbit.frame r (Fin.ofNat 60 j.val)) i.val = _
  have h : Fin.ofNat 60 j.val = j := by
    apply Fin.ext
    exact Nat.mod_eq_of_lt j.isLt
  rw [h]
  exact byte_repeat i.isLt (frameBound r j)

def fixed (n : Nat) (u : List Move) : List Nat :=
  u.map (fun m => ones n * m.val)

theorem decodeFixed {n : Nat} (i : Fin n) (u : List Move) :
    decode i.val (fixed n u) = u := by
  induction u with
  | nil => rfl
  | cons m u ih =>
    have h : byte (ones n * m.val) i.val = m.val :=
      byte_repeat i.isLt (by have := m.isLt; omega)
    simp only [fixed, List.map_cons, decode, h]
    rw [if_pos (by have := m.isLt; omega)]
    change Fin.ofNat 16 m.val :: decode i.val (fixed n u) = m :: u
    rw [ih]
    congr 1
    apply Fin.ext
    exact Nat.mod_eq_of_lt m.isLt

theorem decodeAppend (i : Nat) (u v : List Nat) :
    decode i (u ++ v) = decode i u ++ decode i v := by
  induction u with
  | nil => rfl
  | cons m u ih =>
    simp only [List.cons_append,decode]
    split <;> simp [*]

def walk (n : Nat) (r : Fin 12) (u : List Nat) : Rows :=
  u.foldl (turn n) (root n r)

theorem evalFrame {n : Nat} (r : Fin 12) (i : Fin n) (u : List Nat) :
    run (Fto.Orbit.frame r) (decode i.val u) = lane (walk n r u) i.val := by
  rw [← rootLane r i]
  exact eval i.isLt (root n r) u

/-- A packed equality of coloured endpoints supplies the alignment
hypothesis for every lane. The B route is shared by the batch. -/
theorem aligned {n : Nat} (r t : Fin 12) (u v : List Nat) (d : List Shift)
    (same : ∀ j : Site,
      walk n r (u ++ fixed n (d.map bMove)) j.val = walk n t v j.val)
    (i : Fin n) :
    run (run (Fto.Orbit.frame r) (decode i.val u)) (d.map bMove) =
      run (Fto.Orbit.frame t) (decode i.val v) := by
  have e : lane (walk n r (u ++ fixed n (d.map bMove))) i.val =
      lane (walk n t v) i.val := by
    funext j
    exact congrArg (fun x => byte x i.val) (same j)
  rw [← evalFrame, ← evalFrame, decodeAppend, decodeFixed, run_append] at e
  exact e

theorem coverLane {n : Nat} (r t : Fin 12) (u v : List Nat) (d : List Shift)
    (ulen : u.length ≤ 13) (vlen : v.length ≤ 13)
    (same : ∀ j : Site,
      walk n r (u ++ fixed n (d.map bMove)) j.val = walk n t v j.val)
    (different : ¬ exceptional (cWord d)) (i : Fin n) (w : List Shift) :
    within (run (run (Fto.Orbit.frame r) (decode i.val u)) (w.map bMove)) 23 := by
  apply coverAligned r t _ _ d w
  · exact Nat.le_trans (length_le i.val u) ulen
  · exact Nat.le_trans (length_le i.val v) vlen
  · exact aligned r t u v d same i
  · exact different

theorem fromTests (d : List Shift)
    (h : (∃ i : Tip, cWord d i ≠ i) ∧
      (∃ i : Tip, cWord d i ≠ Fto.Algebra.flip i)) :
    ¬ exceptional (cWord d) := by
  intro e
  rcases e with e|e
  · obtain ⟨i,hi⟩ := h.1
    exact hi (congrFun e i)
  · obtain ⟨i,hi⟩ := h.2
    exact hi (congrFun e i)

end Fto.Lower.GlobalCheckerBatch
