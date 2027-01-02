import Fto.Lower.CheckpointCapacity

/-! A broader obstruction: arbitrary same-face-normalized segments around
one short center-kernel action. Counts are conditional on the native kernel
census and the legal-product domain. -/
namespace Fto.Lower.CenterInsertionCapacity
open Fto.Lower.CheckpointCapacity

def three {α κ γ : Type} (p : List α) (k : List κ)
    (f g h : α → κ → γ) : List γ :=
  products f p k ++ products g p k ++ products h p k

theorem three_length {α κ γ : Type} (p : List α) (k : List κ)
    (f g h : α → κ → γ) :
    (three p k f g h).length = 3 * (p.length * k.length) := by
  simp only [three, List.length_append, products_length]
  omega

def inventory {α κ γ : Type} (plain p10 p11 p12 : List α)
    (k10 k11 k12 : List κ) (base : α → γ) (f g h : α → κ → γ) : List γ :=
  plain.map base ++ three p10 k10 f g h ++ three p11 k11 f g h ++ three p12 k12 f g h

theorem inventory_length {α κ γ : Type} (p p10 p11 p12 : List α)
    (k10 k11 k12 : List κ) (base : α → γ) (f g h : α → κ → γ) :
    (inventory p p10 p11 p12 k10 k11 k12 base f g h).length =
      p.length + 3 * (p10.length*k10.length + p11.length*k11.length + p12.length*k12.length) := by
  simp only [inventory, List.length_append, List.length_map, three_length]
  omega

theorem capacity {α κ γ : Type} (p p10 p11 p12 : List α) (k10 k11 k12 : List κ)
    (base : α → γ) (f g h : α → κ → γ) (targets : List γ)
    (unique : targets.Nodup)
    (covered : targets ⊆ inventory p p10 p11 p12 k10 k11 k12 base f g h) :
    targets.length ≤ p.length + 3 * (p10.length*k10.length +
      p11.length*k11.length + p12.length*k12.length) := by
  have ht := unique.length_le_of_subset covered
  rw [inventory_length] at ht
  exact ht

def words : Nat → Nat
  | 0 => 1
  | n+1 => 16 * 14^n

def pairs (budget : Nat) : Nat :=
  ((List.range (budget+1)).map fun i =>
    ((List.range (budget+1-i)).map fun j => words i * words j).sum).sum

def plain : Nat := ((List.range 14).map words).sum
def cap : Nat := plain + 3 * (5136 * pairs 13 + 6736 * pairs 12 + 93084 * pairs 11)
def domain : Nat := 2759049216000 * 136604160000

theorem numeric_cap : cap = 274195737287563287845 := by decide
theorem twelve_frames_insufficient : 1200 * cap < domain := by decide

#print axioms capacity
#print axioms numeric_cap
#print axioms twelve_frames_insufficient
end Fto.Lower.CenterInsertionCapacity
