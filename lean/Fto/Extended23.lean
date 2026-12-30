import Fto.Second23
import Fto.CombinedSource
import Fto.NineComplete
import Fto.ThirteenClosure

namespace Fto.Physical.KeyBatch.Extended23
open Sliced Combined TwoAnchor
set_option maxRecDepth 8192

structure Certificate where
  group : Group
  proof : ∀ x ∈ group.selected, LongFamily.solves23 x

/-- Prepending a single new marker works even if the two lists overlap. -/
def add (g : Group) (r : Ref g.dst) : Group := ⟨g.dst,r :: g.refs⟩

theorem fromBoth (g : Group) (r : Ref g.dst)
    (base : ∀ x ∈ g.selected, solves x)
    (fresh : ∀ x ∈ r.src.entries, LongFamily.solves23 x) :
    ∀ x ∈ (add g r).selected, LongFamily.solves23 x := by
  intro x hx
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
  have h : byte (r.link.marker ||| marker g.refs) i.val ≠ 0 := by
    change byte (marker (add g r).refs) i.val ≠ 0
    simpa using (List.mem_filter.mp hi).2
  have d : byte (r.link.marker ||| marker g.refs) i.val =
      (byte r.link.marker i.val ||| byte (marker g.refs) i.val) := by
    simp only [byte,Nat.shiftRight_or_distrib,show 256 = 2^8 from rfl,Nat.or_mod_two_pow]
  by_cases e : byte r.link.marker i.val = 0
  · rw [d,e,Nat.zero_or] at h
    have mem : g.dst.entry i.val ∈ g.selected := by
      exact List.mem_map.mpr ⟨i,List.mem_filter.mpr ⟨List.mem_finRange i,by simpa using h⟩,rfl⟩
    exact fun a => weaken (base _ mem a) (by decide)
  · apply fresh
    change g.dst.entry i.val ∈ r.src.entries
    obtain ⟨p,l,eq,ok⟩ := r
    change _ ∈ p.entries
    apply l.inSource ok
    revert e
    cases g with
    | mk dst refs =>
      simp only at eq
      subst dst
      intro e
      exact List.mem_map.mpr ⟨i,List.mem_filter.mpr ⟨List.mem_finRange i,by simpa using e⟩,rfl⟩

theorem source {t : Duo} (ok : Second23.check t = true) :
    ∀ x ∈ t.main.entries, LongFamily.solves23 x := by
  intro x hx
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  exact Second23.sound ok i

/-- Keep the proof independent of the concrete packed numerals. -/
def initial (t : Duo) (ok : t.ok = true) (l : DuoCensus.Link t.main)
    (hl : l.ok = true) : Verified :=
  ⟨⟨l.dst, [⟨t.main,l,rfl,hl⟩]⟩, by
    intro db
    apply Group.covered
    intro r hr
    rcases List.mem_cons.mp hr with rfl | hr
    · exact Combined.duo db ok
    exact False.elim (List.not_mem_nil hr)⟩

def raise (v : Verified) : Certificate :=
  ⟨v.group,fun x h a => weaken (v.proof NineRoutes.checked x h a) (by decide)⟩

def extend (v : Verified) (t : Duo) (ok : Second23.check t = true)
    (l : DuoCensus.Link t.main) (eq : l.dst = v.group.dst)
    (hl : l.ok = true) : Certificate :=
  ⟨add v.group ⟨t.main,l,eq,hl⟩,
    fromBoth v.group ⟨t.main,l,eq,hl⟩ (v.proof NineRoutes.checked) (source ok)⟩

def reached (cs : List Certificate) :=
  ReturnUnion.reached ++ Combined.entries (cs.map Certificate.group)

theorem done (cs : List Certificate) (x : Entry) (h : x ∈ reached cs) :
    LongFamily.solves23 x := by
  rcases List.mem_append.mp h with early | more
  · exact fun w => weaken (ReturnUnion.listedShifts _ early w) (by decide)
  obtain ⟨g,hg,hx⟩ := List.mem_flatMap.mp more
  obtain ⟨c,_,rfl⟩ := List.mem_map.mp hg
  exact c.proof x hx

theorem included {cs : List Certificate}
    (dst : (cs.map Certificate.group).map Group.dst = Thirteen.pages) :
    (reached cs).Sublist Thirteen.reached := by
  have h := Combined.sublist (cs.map Certificate.group)
  rw [dst] at h
  exact (List.Sublist.refl _).append h

theorem tailBound {cs : List Certificate}
    (sub : (reached cs).Sublist Thirteen.reached)
    (ys : List Entry) (nd : ys.Nodup)
    (pending : ∀ y ∈ ys, y ∈ Thirteen.reached ∧ y ∉ reached cs) :
    ys.length + (reached cs).length ≤ 2893661 := by
  have sep : (ys ++ reached cs).Nodup := by
    refine List.nodup_append.mpr ⟨nd,sub.nodup Thirteen.throughThirteen,?_⟩
    rintro x hx y hy rfl
    exact (pending x hx).2 hy
  have h := sep.length_le_of_subset (l₂ := Thirteen.reached) (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact (pending x h).1
    exact sub.subset h)
  rwa [List.length_append,Thirteen.reachedSize] at h

end Fto.Physical.KeyBatch.Extended23
