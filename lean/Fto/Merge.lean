import Fto.Stream
import Fto.KeyList
import Fto.KeyList12

namespace Fto.Physical.KeyBatch
open Sliced Algebra
set_option maxHeartbeats 4000000

/-- Two byte columns encode how far each source lane should move.
Only the final checks matter. No sorting algorithm is trusted. -/
structure Feed where
  pos : Nat
  next : Nat
  skip : Nat
  low : Nat
  high : Nat

namespace Feed

def steps (n : Nat) : Nat → Nat → Nat → List (Nat × Nat)
  | 0, _, _ => []
  | k+1, lo, hi =>
    let x := if k < 8 then lo else hi
    let flags := mask n (x &&& (ones n * (1 <<< (k%8)))) 0
    let dist := 1 <<< k
    let advance := fun v => choose v 0 flags ||| ((v &&& flags) <<< (8*dist))
    (dist, flags <<< (8*dist)) :: steps n k (advance lo) (advance hi)

abbrev Source := {xs : List Page // 0 < xs.length}
def get (xs : Source) (i : Nat) :=
  haveI : NeZero xs.val.length := ⟨Nat.ne_of_gt xs.property⟩
  xs.val.get (Fin.ofNat xs.val.length i)

def stream (v : Feed) (xs : Source) (n : Nat) : Stream :=
  ⟨get xs v.pos, get xs v.next, v.skip, steps n 14 v.low v.high⟩

theorem belongs (v : Feed) (xs : Source) {n i} (hi : i < n)
    (ht : byte ((v.stream xs n).tag n) i ≠ 0)
    (hs : (v.stream xs n).p.ring = (v.stream xs n).q.ring) :
    ((v.stream xs n).p.ring,fun j => byte ((v.stream xs n).col n j) i) ∈
      xs.val.flatMap Page.entries := by
  apply List.mem_flatMap.mpr
  rcases (v.stream xs n).member hi ht hs with h | h
  · exact ⟨_,List.get_mem _ _,h⟩
  · exact ⟨_,List.get_mem _ _,h⟩

end Feed

structure Merge where
  n : Nat
  a : Feed
  b : Feed
  bits : Nat
  first : Nat
  last : Nat

namespace Merge

def fromA : Feed.Source := ⟨pages,by decide +kernel⟩
def fromB : Feed.Source := ⟨Sparse.pages,by decide +kernel⟩
def l (m : Merge) := m.a.stream fromA m.n
def r (m : Merge) := m.b.stream fromB m.n
def pick (m : Merge) (x y : Nat) := choose x y (mask m.n m.bits 0)
def col (m : Merge) (j : Tip) := m.pick (m.l.col m.n j) (m.r.col m.n j)
def out (m : Merge) : Page :=
  ⟨m.l.p.ring,m.n,Array.ofFn m.col,0,[]⟩
def endpoint (m : Merge) (x : Nat) : Entry := (m.l.p.ring, fun j => byte x j.val)
def separate (m u : Merge) := before (m.endpoint m.last) (u.endpoint u.first)

def ok (m : Merge) :=
  decide (m.l.p.ring = m.l.q.ring ∧ m.r.p.ring = m.r.q.ring ∧ m.l.p.ring = m.r.p.ring) &&
  (choose (ones m.n) 0 (mask m.n (m.pick (m.l.tag m.n) (m.r.tag m.n)) 0) == 0) &&
  m.out.ordered &&
  decide (∀ j, byte (m.col j) 0 = byte m.first j.val ∧
               byte (m.col j) (m.n-1) = byte m.last j.val)

theorem getCol (m : Merge) (j : Tip) : m.out.colours.getD j.val 0 = m.col j := by
  simp [out,Array.getD]

theorem order {m : Merge} (h : m.ok = true) : m.out.ordered = true := by
  simp only [ok,Bool.and_eq_true] at h
  exact h.1.2

theorem edges {m : Merge} (h : m.ok = true) :
    m.out.entry 0 = m.endpoint m.first ∧ m.out.entry (m.out.count-1) = m.endpoint m.last := by
  simp only [ok,Bool.and_eq_true,decide_eq_true_eq] at h
  constructor
  · refine Prod.ext rfl ?_
    funext j
    simp only [Page.entry,Page.readKey,getCol]
    exact (h.2 j).1
  · refine Prod.ext rfl ?_
    funext j
    simp only [Page.entry,Page.readKey,getCol]
    exact (h.2 j).2

theorem source {m : Merge} (h : m.ok = true) {x} (hx : x ∈ m.out.entries) :
    x ∈ pages.flatMap Page.entries ∨ x ∈ Sparse.pages.flatMap Page.entries := by
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  have hi : i.val < m.n := i.isLt
  simp only [ok,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at h
  have e := congrArg (fun x => byte x i.val) h.1.1.2
  have one := byte_repeat hi (by decide : 1 < 256)
  rw [Nat.mul_one] at one
  rw [byte_choose hi (by decide),one] at e
  have live : byte (m.pick (m.l.tag m.n) (m.r.tag m.n)) i.val ≠ 0 := by
    intro dead
    rw [ite_eq_left dead] at e
    simp [byte] at e
  have eq : m.out.entry i.val = (m.l.p.ring, fun j => byte (m.col j) i.val) := by
    refine Prod.ext rfl ?_
    funext j
    simp only [Page.entry, Page.readKey, getCol]
  rw [eq]
  simp only [col,pick,byte_choose hi (by decide : 0 < 256)] at live ⊢
  by_cases act : byte m.bits i.val = 0
  · simp only [act,ite_true] at live ⊢
    exact Or.inl (m.a.belongs fromA hi live h.1.1.1.1)
  · simp only [act,ite_false] at live ⊢
    rw [h.1.1.1.2.2]
    exact Or.inr (m.b.belongs fromB hi live h.1.1.1.2.1)

end Merge
end Fto.Physical.KeyBatch
