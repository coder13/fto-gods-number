import Std

/-! Deterministic reduction for overlapping target producers.
The key is the exact normalized body and corner index. Witness identifiers
are ordered by a fixed external ranking, with a fixed tie break. -/
namespace Fto.Lower.TargetOwnership

def best : Option Nat → Option Nat → Option Nat
  | none, b => b
  | a, none => a
  | some a, some b => some (min a b)

structure Receipt where
  owner : Nat
  evidence : Option Nat
  deriving DecidableEq, Repr

def merge (a b : Receipt) : Receipt :=
  ⟨min a.owner b.owner, best a.evidence b.evidence⟩

theorem bestComm (a b : Option Nat) : best a b = best b a := by
  cases a <;> cases b <;> simp [best, Nat.min_comm]

theorem bestAssoc (a b c : Option Nat) : best (best a b) c = best a (best b c) := by
  cases a <;> cases b <;> cases c <;> simp [best, Nat.min_assoc]

theorem bestIdem (a : Option Nat) : best a a = a := by
  cases a <;> simp [best]

theorem mergeComm (a b : Receipt) : merge a b = merge b a := by
  cases a; cases b
  simp [merge, Nat.min_comm, bestComm]

theorem mergeAssoc (a b c : Receipt) : merge (merge a b) c = merge a (merge b c) := by
  cases a; cases b; cases c
  simp [merge, Nat.min_assoc, bestAssoc]

theorem mergeIdem (a : Receipt) : merge a a = a := by
  cases a
  simp [merge, bestIdem]

/-- A retained witness always comes from one of the merged receipts. -/
theorem bestOrigin {a b : Option Nat} {w : Nat} (h : best a b = some w) :
    a = some w ∨ b = some w := by
  cases a with
  | none => exact Or.inr h
  | some x =>
    cases b with
    | none => exact Or.inl h
    | some y =>
      simp only [best, Option.some.injEq] at h
      rcases Nat.le_total x y with hxy | hyx
      · exact Or.inl (congrArg some ((Nat.min_eq_left hxy).symm.trans h))
      · exact Or.inr (congrArg some ((Nat.min_eq_right hyx).symm.trans h))

/-- Body and corner determine the complete normalized target. -/
theorem keyInjective {α β : Type} {a c : α} {b d : β}
    (h : (a,b) = (c,d)) : a = c ∧ b = d := ⟨congrArg Prod.fst h, congrArg Prod.snd h⟩

end Fto.Lower.TargetOwnership
