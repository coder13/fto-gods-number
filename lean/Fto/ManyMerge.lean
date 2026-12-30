import Fto.Merge

namespace Fto.Physical.KeyBatch
open Sliced Algebra

/-- A sorted output page. Each lane uses the first feed with a nonzero
mask byte. The tag check rejects missing lanes. -/
structure ManyMerge (xs : Feed.Source) where
  n : Nat
  ring : RingId
  picks : List (Feed × Nat)
  first : Nat
  last : Nat

namespace ManyMerge

variable {xs : Feed.Source}

def select (xs : Feed.Source) (n : Nat) (read : Stream → Nat) :
    List (Feed × Nat) → Nat
  | [] => 0
  | (v,b) :: vs => choose (select xs n read vs) (read (v.stream xs n)) (mask n b 0)

def matchesRing (xs : Feed.Source) (n : Nat) (r : RingId) (p : Feed × Nat) :=
  let s := p.1.stream xs n
  decide (s.p.ring = r ∧ s.q.ring = r)

def col (m : ManyMerge xs) (j : Tip) :=
  select xs m.n (fun s => s.col m.n j) m.picks

def out (m : ManyMerge xs) : Page :=
  ⟨m.ring,m.n,Array.ofFn m.col,0,[]⟩

def endpoint (m : ManyMerge xs) (x : Nat) : Entry := (m.ring, fun j => byte x j.val)
def separate (m u : ManyMerge xs) := before (m.endpoint m.last) (u.endpoint u.first)

def ok (m : ManyMerge xs) :=
  m.picks.all (matchesRing xs m.n m.ring) &&
  (choose (ones m.n) 0 (mask m.n (select xs m.n (·.tag m.n) m.picks) 0) == 0) &&
  m.out.ordered &&
  decide (∀ j, byte (m.col j) 0 = byte m.first j.val ∧
               byte (m.col j) (m.n-1) = byte m.last j.val)

theorem getCol (m : ManyMerge xs) (j : Tip) : m.out.colours.getD j.val 0 = m.col j := by
  simp [out,Array.getD]

theorem order {m : ManyMerge xs} (h : m.ok = true) : m.out.ordered = true := by
  simp only [ok,Bool.and_eq_true] at h
  exact h.1.2

theorem edges {m : ManyMerge xs} (h : m.ok = true) :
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

theorem selected {n i : Nat} {r : RingId} {ps : List (Feed × Nat)} (hi : i < n)
    (rings : ps.all (matchesRing xs n r) = true)
    (live : byte (select xs n (·.tag n) ps) i ≠ 0) :
    (r,fun j => byte (select xs n (fun s => s.col n j) ps) i) ∈
      xs.val.flatMap Page.entries := by
  induction ps with
  | nil => simp [select,byte] at live
  | cons p ps ih =>
    obtain ⟨v,b⟩ := p
    simp only [List.all_cons,Bool.and_eq_true,matchesRing,decide_eq_true_eq] at rings
    simp only [select,byte_choose hi (by decide : 0 < 256)] at live ⊢
    by_cases act : byte b i = 0
    · simp only [act,ite_true] at live ⊢
      exact ih rings.2 live
    · simp only [act,ite_false] at live ⊢
      rw [← rings.1.1]
      exact v.belongs xs hi live (rings.1.1.trans rings.1.2.symm)

theorem source {m : ManyMerge xs} (h : m.ok = true) {x} (hx : x ∈ m.out.entries) :
    x ∈ xs.val.flatMap Page.entries := by
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  have hi : i.val < m.n := i.isLt
  simp only [ok,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at h
  have e := congrArg (fun x => byte x i.val) h.1.1.2
  have one := byte_repeat hi (by decide : 1 < 256)
  rw [Nat.mul_one] at one
  rw [byte_choose hi (by decide),one] at e
  have eq : m.out.entry i.val = (m.ring, fun j => byte (m.col j) i.val) := by
    refine Prod.ext rfl ?_
    funext j
    simp only [Page.entry,Page.readKey,getCol]
  rw [eq]
  apply selected hi h.1.1.1
  intro dead
  rw [ite_eq_left dead] at e
  simp [byte] at e

private theorem minimal {α} (ys : List α)
    (h : ∀ zs : List α, ys ⊆ zs → ys.length ≤ zs.length) : ys.Nodup := by
  induction ys with
  | nil => exact List.nodup_nil
  | cons a ys ih =>
    apply List.nodup_cons.mpr
    constructor
    · intro ha
      have small := h ys (List.cons_subset.mpr ⟨ha,List.Subset.refl _⟩)
      simp at small
      omega
    · apply ih
      intro zs sub
      simpa using h (a :: zs) (List.cons_subset_cons a sub)

theorem noDuplicates {ms : List (ManyMerge xs)} (hc : ms.all ManyMerge.ok = true)
    (hs : ms.Pairwise fun m u => m.separate u = true)
    (size : (ms.map ManyMerge.n).sum = (xs.val.map Page.count).sum) :
    (xs.val.flatMap Page.entries).Nodup := by
  have good := List.all_eq_true.mp hc
  have unique : ((ms.map ManyMerge.out).flatMap Page.entries).Nodup := by
    apply distinct
    · apply List.all_eq_true.mpr
      intro p hp
      obtain ⟨m,hm,rfl⟩ := List.mem_map.mp hp
      exact order (good m hm)
    · apply List.pairwise_map.mpr
      apply hs.imp_of_mem
      intro m u hm hu sep
      rw [Page.prior,(edges (good m hm)).2,(edges (good u hu)).1]
      exact sep
  have len (ps : List Page) : (ps.flatMap Page.entries).length = (ps.map Page.count).sum := by
    simp [List.length_flatMap,Page.entries]
  apply minimal
  intro zs sub
  rw [len,← size]
  have bound := unique.length_le_of_subset (l₂ := zs) (by
    intro x hx
    obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp hx
    obtain ⟨m,hm,rfl⟩ := List.mem_map.mp hp
    exact sub (source (good m hm) he))
  rw [len,List.map_map] at bound
  exact bound

end ManyMerge
end Fto.Physical.KeyBatch
