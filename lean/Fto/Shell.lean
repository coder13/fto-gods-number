import Fto.Algebra
import Fto.ShellData
namespace Fto.Shell
open Fto.Algebra
abbrev Index := Fin 11520
def row (c : Index) := (page (c.val / 16) >>> (1051 * (c.val % 16))) % 2^1051
def packed (c : Index) := row c % 2^48
def perm (c : Index) := lookup (packed c)
def prev (c : Index) (m : Shift) : Index :=
  Fin.ofNat 11520 ((row c >>> (48+14*m.val)) % 2^14)
def shells (c : Index) := row c >>> 160
def reach (c : Index) := shells c ||| ((2^81-1) <<< 891)
def start (c : Index) : Nat := if c.val = 0 then (2^972-1)/(2^81-1) else 0
def stride (m : Shift) := 3^(m.val%4)
def up (m : Shift) := 81 + stride m * (1+m.val/4)
def down (m : Shift) := 81 - stride m * (2-m.val/4)
def forward (m : Shift) (r : Nat) :=
  ((r &&& mask m.val) <<< up m) |||
  ((r &&& (mask m.val ^^^ (2^891-1))) <<< down m)
def gather (c : Index) : List Shift → Nat
  | [] => start c
  | m::ms => forward m (shells (prev c m)) ||| gather c ms
def allMoves : List Shift := [0,1,2,3,4,5,6,7]
def checks (c : Index) :=
  decide (∀ m : Shift, ∀ i : Tip, turn m (perm (prev c m) i) = perm c i) &&
  ((reach c &&& gather c allMoves) == reach c) &&
  (packed c == 0xba9876543210 || packed c == 0x840b132a6579 ||
    shells c >>> 810 == 2^81-1)

def part (lo n : Nat) :=
  (List.range n).all fun i => checks (Fin.ofNat 11520 (lo+i))

end Fto.Shell

namespace Fto.Shell
def Covered (lo hi : Nat) : Prop :=
  ∀ i, lo ≤ i → i < hi → checks (Fin.ofNat 11520 i) = true

theorem combine {lo mid hi : Nat} (l : Covered lo mid) (r : Covered mid hi) : Covered lo hi := by
  intro i ha hb
  by_cases h : i < mid
  · exact l i ha h
  · exact r i (by omega) hb

theorem block (lo : Nat) (h : part lo 32 = true) : Covered lo (lo+32) := by
  intro i ha hb
  have ok : checks (Fin.ofNat 11520 (lo+(i-lo))) = true :=
    List.all_eq_true.mp h (i-lo) (List.mem_range.mpr (by omega))
  rwa [Nat.add_sub_of_le ha] at ok
end Fto.Shell
