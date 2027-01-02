import Fto.Lower.Normal
import Fto.Lower.CenterInsertionCapacity

/-! Count normal scrambles using the certified adjacent-face rules. -/
namespace Fto.Lower.TraceCapacity
open Fto Fto.Lower
open Fto.Lower.CenterInsertionCapacity

def low (m : Move) : Bool := [0,1,2,4].contains (face m)

def u : Nat → Nat
  | 0 => 1
  | n+1 => 6 * u n + 8 * v n
where
  v : Nat → Nat
    | 0 => 1
    | n+1 => 6 * u n + 6 * v n

def v := u.v

def continuations (a : Move) : Nat → Nat
  | 0 => 1
  | n+1 => (((List.finRange 16).filter (allow a)).map
      (fun b => continuations b n)).sum

private theorem sum_weights (l : List Move) (x y : Nat) :
    (l.map (fun b => if low b then x else y)).sum =
      l.countP low * x + l.countP (fun b => !low b) * y := by
  induction l with
  | nil => simp
  | cons a l ih =>
    cases h : low a <;> simp [h, ih, Nat.succ_mul] <;> omega

private theorem low_counts : ∀ a : Move,
    (((List.finRange 16).filter (allow a)).countP low = 6) ∧
    (((List.finRange 16).filter (allow a)).countP (fun b => !low b) =
      if low a then 8 else 6) := by decide +kernel

private theorem transition (a : Move) (x y : Nat) :
    (((List.finRange 16).filter (allow a)).map
      (fun b => if low b then x else y)).sum =
      (if low a then 6*x + 8*y else 6*x + 6*y) := by
  rw [sum_weights, (low_counts a).1, (low_counts a).2]
  cases low a <;> simp

theorem continuations_eq (a : Move) (n : Nat) :
    continuations a n = if low a then u n else v n := by
  induction n generalizing a with
  | zero => simp [continuations, u, v, u.v]
  | succ n ih =>
    simp only [continuations, ih]
    rw [transition]
    simp [u, v, u.v]

def paths : Nat → Nat
  | 0 => 1
  | n+1 => 8 * u n + 8 * v n

private theorem all_counts :
    (List.finRange 16).countP low = 8 ∧
    (List.finRange 16).countP (fun b => !low b) = 8 := by decide +kernel

theorem paths_eq (n : Nat) :
    (((List.finRange 16).map (fun a => continuations a n)).sum) = paths (n+1) := by
  simp only [continuations_eq]
  rw [sum_weights, all_counts.1, all_counts.2]
  rfl

def valid : List Move → Prop
  | [] => True
  | [_] => True
  | a :: b :: w => allow a b = true ∧ valid (b :: w)

def tails (a : Move) : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => ((List.finRange 16).filter (allow a)).flatMap
      (fun b => (tails b n).map (b :: ·))

theorem tails_length (a : Move) (n : Nat) : (tails a n).length = continuations a n := by
  induction n generalizing a with
  | zero => rfl
  | succ n ih =>
    simp only [tails, List.length_flatMap, List.length_map, ih, continuations]

theorem tails_complete (a : Move) (w : List Move) (h : valid (a :: w)) :
    w ∈ tails a w.length := by
  induction w generalizing a with
  | nil => simp [tails]
  | cons b w ih =>
    have hh : allow a b = true ∧ valid (b :: w) := h
    change b :: w ∈ ((List.finRange 16).filter (allow a)).flatMap _
    apply List.mem_flatMap.mpr
    refine ⟨b, List.mem_filter.mpr ⟨List.mem_finRange b, hh.1⟩, ?_⟩
    exact List.mem_map.mpr ⟨w, ih b hh.2, rfl⟩

theorem normal_valid (w : List Move) (h : normal w) : valid w := by
  induction w with
  | nil => trivial
  | cons a w ih =>
    cases w with
    | nil => trivial
    | cons b w =>
      exact ⟨h [] a b w rfl, ih (fun p x y q he =>
        h (a :: p) x y q (by simp [he]))⟩

def exactWords : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => (List.finRange 16).flatMap (fun a => (tails a n).map (a :: ·))

theorem exactWords_length (n : Nat) : (exactWords n).length = paths n := by
  cases n with
  | zero => rfl
  | succ n =>
    simp only [exactWords, List.length_flatMap, List.length_map, tails_length]
    exact paths_eq n

theorem exactWords_complete (w : List Move) (h : valid w) :
    w ∈ exactWords w.length := by
  cases w with
  | nil => simp [exactWords]
  | cons a w =>
    apply List.mem_flatMap.mpr
    refine ⟨a, List.mem_finRange a, ?_⟩
    exact List.mem_map.mpr ⟨w, tails_complete a w h, rfl⟩

theorem normalized_inventory (s : State) (w : List Move) :
    ∃ v, v.length ≤ w.length ∧ run s v = run s w ∧ v ∈ exactWords v.length := by
  obtain ⟨v, hl, he, hn⟩ := normalize s w
  exact ⟨v, hl, he, exactWords_complete v (normal_valid v hn)⟩

-- The inventory bound uses the same three insertion locations as CenterInsertionCapacity.
def total (n : Nat) : Nat := ((List.range (n+1)).map paths).sum
def pairs (n : Nat) : Nat :=
  ((List.range (n+1)).map fun i =>
    ((List.range (n+1-i)).map fun j => paths i * paths j).sum).sum
def cap : Nat := total 13 + 3 * (5136 * pairs 13 + 6736 * pairs 12 + 93084 * pairs 11)
def domain : Nat := 2759049216000 * 136604160000

theorem improved : cap < CenterInsertionCapacity.cap := by decide
theorem numeric_cap : cap = 116776729649629109781 := by decide

theorem twelve_frames_below_point_four_percent : 3000 * cap < domain := by decide

#print axioms transition
#print axioms continuations_eq
#print axioms paths_eq
#print axioms improved
#print axioms normalized_inventory
#print axioms numeric_cap
#print axioms twelve_frames_below_point_four_percent
end Fto.Lower.TraceCapacity
