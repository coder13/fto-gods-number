import Fto.EdgeCodec
import Fto.RepeatPlane

namespace Fto.Physical.ProductGraph.EdgePlanes
open RepeatPlane Unshuffle EdgeLayout EdgeSites
set_option maxHeartbeats 2000000

private def union {n} (v : Fin n → Nat) (ks : List (Fin n)) :=
  ks.foldr (fun k t => v k ||| t) 0

private theorem union_read {n} (v : Fin n → Nat) (ks : List (Fin n)) (i : Nat) :
    (union v ks).testBit i = true ↔ ∃ k ∈ ks, (v k).testBit i = true := by
  unfold union
  induction ks with
  | nil => simp
  | cons a ks ih => simp [Nat.testBit_or, Bool.or_eq_true, ih]

private def merge {n r} [NeZero r] (L : Layer n r) (s t : Nat)
    (u : Row 3) (v : Row n) (j : Fin (n+3)) : Nat :=
  union (fun k => periodic r s t (fun a => decide (L.pick a j = k)) &&&
    concat u v k) (List.finRange _)

private theorem merge_read {n r} [NeZero r] (L : Layer n r) (s t : Nat)
    (u : Row 3) (v : Row n) (j : Fin (n+3)) (i x : Nat)
    (hs : 0 < s) (hi : i < t*(r*s)) (a : Row 3) (b : Row n)
    (ha : ∀ k, (u k).testBit i = decide (a k = x))
    (hb : ∀ k, (v k).testBit i = decide (b k = x)) :
    (merge L s t u v j).testBit i =
      decide (L.shuffle (Fin.ofNat r (i/s)) a b j = x) := by
  have h (k : Fin (n+3)) : (concat u v k).testBit i = decide (concat a b k = x) := by
    unfold concat
    split
    · apply ha
    · apply hb
  apply Bool.eq_iff_iff.mpr
  simp [merge, union_read, Nat.testBit_and, testBit_periodic r s t _ i hs hi, h, Layer.shuffle]
  exact (decide_eq_true_iff).symm

private def ones := periodic 2 1 1478400 (fun _ => true)

private theorem ones_read (i : E) : ones.testBit i.val = true :=
  testBit_periodic 2 1 1478400 _ _ (by decide) i.isLt

private def group (k : Fin 4) (p x : Nat) (j : Fin 3) :=
  (if tp k (tri (true,0) j) = x then p else 0) |||
  (if tp k (tri (false,0) j) = x then ones ^^^ p else 0)

private theorem group_read (k : Fin 4) (p x : Nat) (i : E) (b : Bool)
    (h : p.testBit i.val = b) (j : Fin 3) :
    (group k p x j).testBit i.val = decide ((triple (tp k)).draw (b,0) j = x) := by
  change _ = decide (tp k (tri (b,0) j) = x)
  unfold group
  split <;> split <;> cases b <;> simp_all [Nat.testBit_or,Nat.testBit_xor,ones_read]

private def flipPlane (s t : Nat) := periodic 2 s t (fun a => a.val == 1)
private def p := flipPlane 1 1478400
private def q := flipPlane 2 739200
private def z := flipPlane 4 369600
private def w := ones ^^^ (p ^^^ q ^^^ z ^^^ periodic 20 147840 1 six.sign ^^^
    periodic 84 1760 20 nine.sign ^^^ periodic 220 8 1680 twelve.sign)

def all (j : Site) (x : Nat) : Nat :=
  merge twelve 8 1680 (group 0 p x)
    (merge nine 1760 20 (group 1 q x)
      (merge six 147840 1 (group 2 z x) (group 3 w x))) (EdgeCodec.address j)

theorem read (i : E) (j : Site) (x : Nat) :
    (all j x).testBit i.val = decide (EdgeCodec.state i j = x) := by
  have hp : p.testBit i.val = (i.val % 2 == 1) := by
    unfold p flipPlane
    rw [testBit_periodic _ _ _ _ _ (by decide) i.isLt, Nat.div_one]
    rfl
  have hq : q.testBit i.val = (i.val / 2 % 2 == 1) :=
    testBit_periodic 2 2 739200 (fun a => a.val == 1) _ (by decide) i.isLt
  have hz : z.testBit i.val = (i.val / 4 % 2 == 1) :=
    testBit_periodic 2 4 369600 (fun a => a.val == 1) _ (by decide) i.isLt
  have hw : w.testBit i.val = (EdgeNumber.decode i).2.2.2.2.2.2.1 := by
    simp only [w,Nat.testBit_xor,ones_read,hp,hq,hz,
      testBit_periodic 20 147840 1 _ i.val (by decide) i.isLt,
      testBit_periodic 84 1760 20 _ i.val (by decide) i.isLt,
      testBit_periodic 220 8 1680 _ i.val (by decide) i.isLt, Bool.true_xor]
    rfl
  let c := EdgeNumber.decode i
  let a := (triple (tp 0)).draw c.2.1
  let b := (triple (tp 1)).draw c.2.2.2.1
  let d := (triple (tp 2)).draw c.2.2.2.2.2.1
  let e := (triple (tp 3)).draw c.2.2.2.2.2.2
  exact merge_read twelve 8 1680 _ _ (EdgeCodec.address j) i.val x (by decide) i.isLt
    a (nine.shuffle c.2.2.1 b (six.shuffle c.2.2.2.2.1 d e)) (group_read 0 p x i _ hp)
    (fun k => merge_read nine 1760 20 _ _ k i.val x (by decide) i.isLt
      b (six.shuffle c.2.2.2.2.1 d e) (group_read 1 q x i _ hq)
      (fun l => merge_read six 147840 1 _ _ l i.val x (by decide) i.isLt
        d e (group_read 2 z x i _ hz) (group_read 3 w x i _ hw)))

end Fto.Physical.ProductGraph.EdgePlanes
