import Fto.EdgeLayout
import Fto.UnshuffleData

namespace Fto.Physical.ProductGraph.EdgeNumber
open EdgeLayout Unshuffle

abbrev Code := Fin 220 × Choice3 × Fin 84 × Choice3 × Fin 20 × Choice3 × Choice3

def total (c : Code) : Bool :=
  c.2.1.1 ^^ (c.2.2.2.1.1 ^^ (c.2.2.2.2.2.1.1 ^^ c.2.2.2.2.2.2.1 ^^
    six.sign c.2.2.2.2.1) ^^ nine.sign c.2.2.1) ^^ twelve.sign c.1

/-- The four cyclic offsets are invisible to the one-side projection. -/
def clean (c : Code) : Code :=
  let (a,x,b,y,d,z,w) := c
  (a,(x.1,0),b,(y.1,0),d,(z.1,0),(w.1,0))

private def last (x y z s t u : Bool) : Bool := !(x ^^ y ^^ z ^^ s ^^ t ^^ u)

private theorem last_iff : ∀ x y z w s t u : Bool,
    (x ^^ (y ^^ (z ^^ w ^^ s) ^^ t) ^^ u) = true ↔ last x y z s t u = w := by
  decide +kernel

/-- The ordered triples in Rust piece order form an odd permutation.
The last reversal bit restores odd parity relative to that ordering. -/
def decode (i : E) : Code :=
  let a := Fin.ofNat 220 (i.val / 8)
  let b := Fin.ofNat 84 (i.val / 1760)
  let d := Fin.ofNat 20 (i.val / 147840)
  let x := i.val % 2 == 1
  let y := i.val / 2 % 2 == 1
  let z := i.val / 4 % 2 == 1
  (a,(x,0),b,(y,0),d,(z,0),(last x y z (six.sign d) (nine.sign b) (twelve.sign a),0))

private def bit (x : Bool) : Nat := if x then 1 else 0

private theorem bit_lt (x : Bool) : bit x < 2 := by cases x <;> decide

private def packCode (a : Fin 220) (b : Fin 84) (d : Fin 20) (x y z : Bool) : E :=
  ⟨bit x + 2 * (bit y + 2 * (bit z + 2 * (a.val + 220 * (b.val + 84 * d.val)))), by
    have := bit_lt x
    have := bit_lt y
    have := bit_lt z
    omega⟩

/-- AeSym stores the first three reversal bits below the multiset rank. -/
def encode (c : Code) : E :=
  let (a,x,b,y,d,z,_) := c
  packCode a b d x.1 y.1 z.1

theorem odd (i : E) : total (decode i) = true := by
  apply (last_iff _ _ _ _ _ _ _).mpr
  rfl

theorem roundtrip (c : Code) (h : total c = true) : decode (encode c) = clean c := by
  rcases c with ⟨a,x,b,y,d,z,w⟩
  have hw := (last_iff x.1 y.1 z.1 w.1 (six.sign d) (nine.sign b) (twelve.sign a)).mp h
  let i := packCode a b d x.1 y.1 z.1
  have := bit_lt x.1
  have := bit_lt y.1
  have := bit_lt z.1
  have hx : (i.val % 2 == 1) = x.1 := by
    rw [show i.val % 2 = bit x.1 by unfold i packCode; simp only; omega]
    cases x.1 <;> rfl
  have hy : (i.val / 2 % 2 == 1) = y.1 := by
    rw [show i.val / 2 % 2 = bit y.1 by unfold i packCode; simp only; omega]
    cases y.1 <;> rfl
  have hz : (i.val / 4 % 2 == 1) = z.1 := by
    rw [show i.val / 4 % 2 = bit z.1 by unfold i packCode; simp only; omega]
    cases z.1 <;> rfl
  have ha : Fin.ofNat 220 (i.val / 8) = a := Fin.ext (by
    change i.val / 8 % 220 = a.val
    unfold i packCode; simp only; omega)
  have hb : Fin.ofNat 84 (i.val / 1760) = b := Fin.ext (by
    change i.val / 1760 % 84 = b.val
    unfold i packCode; simp only; omega)
  have hd : Fin.ofNat 20 (i.val / 147840) = d := Fin.ext (by
    change i.val / 147840 % 20 = d.val
    unfold i packCode; simp only; omega)
  change decode i = _
  simp only [decode,ha,hb,hd,hx,hy,hz,hw]
  rfl

end Fto.Physical.ProductGraph.EdgeNumber
