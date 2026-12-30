import Fto.PairNine
import Fto.NineIndex
import Fto.SmallNine

namespace Fto.NineTest
open Algebra Shell Multi SmallNine
attribute [local irreducible] Shell.page

abbrev Table := Index → Vector4 → List Coord

/-- A table may overestimate the intersection for any relative shift. -/
def Complete (db : Table) : Prop :=
  ∀ i, ∀ p ∈ Thin9.tails, ∀ q ∈ Thin9.tails, perm p.1 = perm i ∘ perm q.1 →
    p ∈ db i (fun j => offset p.2 j - offset q.2 j)

def index (d : List Shift) : Index := Fin.ofNat 11520 (NineIndex.decode (cWord d))
def choices (db : Table) (d : List Shift) := db (index d) (offset (eWord d))

theorem index_ok (d : List Shift) : perm (index d) = cWord d := by
  obtain ⟨i,hi⟩ := represented HA.valid d
  unfold index
  rw [← hi,NineIndex.decode_perm]
  exact congrArg perm (Fin.ext (Nat.mod_eq_of_lt i.isLt))

variable {s : State} {db : Table} {d a : List Shift}

theorem survives (ok : Complete db) (hs : within s 13)
    (hd : within (run s (d.map move)) 13) (w : List Shift)
    (bad : ¬ within (run s (w.map move)) 22) :
    ∃ p ∈ choices db d, AtShift s p (run s (w.map move)) := by
  obtain ⟨p,hp,pc,pe⟩ := PairNine.tail hs w bad
  obtain ⟨q,hq,rel,he⟩ := PairNine.otherTail hd bad (p := p) pc pe
  rw [← index_ok d] at rel
  refine ⟨p,?_,realizes s p w pc pe⟩
  unfold choices
  rw [← he]
  exact ok _ p hp q hq rel

/-- Extra anchors may be selected separately for each candidate shift. -/
def closes (db : Table) (d : List Shift) (xs : List (List Shift)) :=
  (choices db d).all fun p => xs.any fun u => (Pair.net p.1 u).testBit (addr 9 p.2)

theorem finish (ok : Complete db) (hs : within s 13)
    (hd : within (run s (d.map move)) 13) {xs : List (List Shift)}
    (extra : ∀ a ∈ xs, within (run s (a.map move)) 13)
    (checked : closes db d xs = true) (w : List Shift) :
    within (run s (w.map move)) 22 := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨p,hp,ht⟩ := survives ok hs hd w bad
  obtain ⟨u,hu,h⟩ := List.any_eq_true.mp (List.all_eq_true.mp checked p hp)
  obtain ⟨v,hl,hc,he⟩ := Pair.fromBall HA.valid u p.1 9 p.2 h
  apply bad
  rw [Multi.unique ht (realizes s p (u ++ v) hc he),Coverage.turns,List.map_append,run_append]
  exact via _ (extra u hu) v (k:=9) ⟨v,hl,rfl,rfl⟩

end Fto.NineTest
