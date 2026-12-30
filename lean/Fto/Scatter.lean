import Fto.SelectTips

namespace Fto.Physical.KeyBatch
open Sliced Algebra

structure Scatter where
  parent : Triple
  sub : Page
  stages : List (Nat × Nat)

namespace Scatter

def step (n x : Nat) (p : Nat × Nat) :=
  choose x (x <<< (8*p.1)) (mask n p.2 0)

abbrev agrees (s : Scatter) (src dst : Nat) :=
  let m := mask s.parent.main.count s.parent.marked 0
  choose dst 0 m = choose (s.stages.foldl (step s.parent.main.count) src) 0 m

def ok (s : Scatter) : Bool :=
  s.sub.goodAt 12 && decide (s.parent.main.ring = s.sub.ring) &&
  decide (s.agrees (ones s.sub.count) (ones s.parent.main.count)) &&
  decide (∀ c : Fin 12, s.agrees (s.sub.colours.getD c.val 0)
    (s.parent.main.colours.getD c.val 0))

private theorem shifted (x i k : Nat) :
    byte (x <<< (8*k)) i = if k ≤ i then byte x (i-k) else 0 := by
  unfold byte
  split
  · rw [show 8*i = 8*k + 8*(i-k) by omega, Nat.shiftRight_add, Nat.shiftLeft_shiftRight]
  · rw [show 8*k = (8*k-8*i-8+8) + 8*i by omega, Nat.shiftLeft_add,
      Nat.shiftLeft_shiftRight, Nat.shiftLeft_add, Nat.shiftLeft_eq _ 8]
    exact Nat.mul_mod_left _ _

private theorem traceLane {n i : Nat} (hi : i < n) (xs : List (Nat × Nat)) (tag : Nat)
    (live : byte (xs.foldl (step n) tag) i ≠ 0) :
    ∃ j, j < n ∧ byte tag j ≠ 0 ∧ ∀ x, byte (xs.foldl (step n) x) i = byte x j := by
  induction xs generalizing tag with
  | nil => exact ⟨i,hi,live,fun _ => rfl⟩
  | cons p ps ih =>
    obtain ⟨j,hj,h,read⟩ := ih (step n tag p) live
    simp only [List.foldl_cons,read,step,byte_choose hj (by decide : 0 < 256),shifted] at h ⊢
    split at h
    · rename_i e
      exact ⟨j,hj,h,fun x => by simp [e]⟩
    · rename_i e
      split at h
      · rename_i f
        exact ⟨j-p.1,by omega,h,fun x => by simp [e,f]⟩
      · contradiction

private theorem bound {n i : Nat} (h : byte (ones n) i ≠ 0) : i < n := by
  apply Classical.byContradiction
  intro hn
  have a : 0 < 2^(8*n) := Nat.pow_pos (by decide)
  have b := Nat.pow_le_pow_right (n := 2) (by decide) (show 8*n ≤ 8*i by omega)
  apply h
  unfold byte ones
  rw [Nat.shiftLeft_eq,Nat.one_mul,Nat.shiftRight_eq_div_pow,
    Nat.div_eq_of_lt (by omega),Nat.zero_mod]

theorem primary {s : Scatter} (h : s.ok = true) : s.sub.goodAt 12 = true := by
  simp only [ok,Bool.and_eq_true] at h
  exact h.1.1.1

theorem hit {s : Scatter} (h : s.ok = true) (i : Fin s.parent.main.count)
    (m : byte s.parent.marked i.val = 0) :
    ∃ j : Fin s.sub.count, s.parent.main.ring = s.sub.ring ∧ s.parent.main.key i = s.sub.key j := by
  simp only [ok,Bool.and_eq_true,decide_eq_true_eq] at h
  have read {x y} (a : s.agrees x y) :
      byte y i.val = byte (s.stages.foldl (step s.parent.main.count) x) i.val := by
    unfold agrees at a
    have e := congrArg (fun z => byte z i.val) a
    simpa only [byte_choose i.isLt (by decide : 0 < 256),m,ite_true] using e
  have live := (read h.1.2).symm
  have one := byte_repeat i.isLt (by decide : 1 < 256)
  rw [Nat.mul_one] at one
  obtain ⟨j,_,hj,r⟩ := traceLane i.isLt s.stages (ones s.sub.count)
    (by rw [live,one]; decide)
  refine ⟨⟨j,bound hj⟩,h.1.1.2,?_⟩
  funext c
  exact (read (h.2 c)).trans (r _)

end Scatter
end Fto.Physical.KeyBatch
