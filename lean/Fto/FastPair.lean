import Fto.FlipRows

namespace Fto.Relative13
open Algebra Shell

def full (i : Index) : Bool := (reach i >>> 729) % (2^81) == 2^81-1

theorem nine {i : Index} (h : full i = true) (e : Edge) :
    (reach i).testBit (addr 9 e) = true := by
  have b := congrArg (fun n : Nat => n.testBit e.val) (beq_iff_eq.mp h)
  simp only [Nat.testBit_mod_two_pow, Nat.testBit_shiftRight, Nat.testBit_two_pow_sub_one,
    e.isLt, decide_true, Bool.true_and] at b
  exact b

def fast (i : Index) : Bool :=
  full i && full (partner i) &&
    decide (∀ j, perm (partner i) j = perm i (Algebra.flip j))

theorem sufficient {u v : List Shift} {i : Index} (h : fast i = true)
    (rel : perm i = cWord (back v ++ u)) : check u v i (partner i) = true := by
  simp only [fast,Bool.and_eq_true,decide_eq_true_eq] at h
  simp only [check,Bool.and_eq_true,decide_eq_true_eq,← rel]
  exact ⟨fun j => ⟨trivial,h.2 j⟩,fun e => ⟨nine h.1.1 e,nine h.1.2 e⟩⟩

def chunk (i : Nat) :=
  ((List.range 128).filter fun j => fast (Fin.ofNat 11520 (128*i+j))).length

def total : Nat → Nat
  | 0 => 0
  | i+1 => total i + chunk i

end Fto.Relative13
