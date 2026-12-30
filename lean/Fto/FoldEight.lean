import Fto.DeepUniform

namespace Fto.Physical.FoldEight

/-- One bit for each nonempty byte of eight consecutive mask words,
in the low-byte-first order of the GROUP = 8 folding loop. -/
def summary (read : Nat → UInt32) : UInt32 :=
  UInt32.ofNat ((List.range 32).foldr (fun j live =>
    if ((read (j / 4)).toNat >>> ((j % 4) * 8)) &&& 255 ≠ 0 then
      live ||| 2 ^ j
    else live) 0)

private theorem window (x offset width k : Nat) (hk : k < width)
    (h : x.testBit (offset + k) = true) :
    (x >>> offset) &&& (2 ^ width - 1) ≠ 0 := by
  intro hz
  have := congrArg (fun n : Nat => n.testBit k) hz
  simp [Nat.testBit_shiftRight, h, hk] at this

private theorem flagged (p : Nat → Prop) [DecidablePred p] (j : Nat) (hp : p j)
    (js : List Nat) (mem : j ∈ js) :
    (js.foldr (fun k live => if p k then live ||| 2 ^ k else live) 0).testBit j = true := by
  induction js with
  | nil => simp at mem
  | cons k ks ih =>
    rw [List.foldr_cons]
    rcases List.mem_cons.mp mem with rfl | rest
    · rw [ite_eq_left hp, Nat.testBit_or, Nat.testBit_two_pow_self, Bool.or_true]
    · split
      · rw [Nat.testBit_or, ih rest, Bool.true_or]
      · exact ih rest

theorem marked (read : Nat → UInt32) (i : Nat) (hi : i < 256)
    (h : (read (i/32)).toNat.testBit (i%32) = true) :
    (summary read).toNat.testBit (i/8) = true := by
  have hj : i / 8 < 32 := by omega
  rw [summary, UInt32.toNat_ofNat', Nat.testBit_mod_two_pow, decide_eq_true hj, Bool.true_and]
  refine flagged (fun j => ((read (j / 4)).toNat >>> ((j % 4) * 8)) &&& 255 ≠ 0)
    (i / 8) ?_ _ (List.mem_range.mpr hj)
  apply window _ _ 8 (i % 8) (by omega)
  rw [show i / 8 / 4 = i / 32 by omega, show i / 8 % 4 * 8 + i % 8 = i % 32 by omega]
  exact h

theorem groupMask (b : UInt32) (i : Nat) (hi : i < 256)
    (h : b.toNat.testBit (i/8) = true) :
    ((b.toNat >>> (4*(i/32))) &&& 15) ≠ 0 := by
  have word : i / 32 < 8 := Nat.div_lt_of_lt_mul hi
  apply window _ _ 4 (i / 8 % 4) (by omega)
  rw [show 4 * (i / 32) + i / 8 % 4 = i / 8 by omega]
  exact h

end Fto.Physical.FoldEight
