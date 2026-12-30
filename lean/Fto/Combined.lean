import Fto.DuoCensus.Link

namespace Fto.Physical.KeyBatch.Combined
open Algebra Sliced DuoCensus

/-- Each source can have its own layout, but all its marked lanes must
match the destination page of the group. -/
structure Ref (dst : Page) where
  src : Page
  link : Link src
  eq : link.dst = dst
  ok : link.ok = true

structure Group where
  dst : Page
  refs : List (Ref dst)

def marker {dst : Page} (rs : List (Ref dst)) : Nat :=
  rs.foldr (fun r acc => r.link.marker ||| acc) 0

private theorem witness {dst : Page} (rs : List (Ref dst)) (i : Nat)
    (h : byte (marker rs) i ≠ 0) : ∃ r ∈ rs, byte r.link.marker i ≠ 0 := by
  induction rs with
  | nil => simp [marker,byte] at h
  | cons r rs ih =>
    change byte (r.link.marker ||| marker rs) i ≠ 0 at h
    have eq (a b : Nat) : byte (a ||| b) i = byte a i ||| byte b i := by
      simp only [byte, Nat.shiftRight_or_distrib, show 256 = 2^8 from rfl, Nat.or_mod_two_pow]
    rw [eq, ne_eq, Nat.or_eq_zero_iff] at h
    by_cases e : byte r.link.marker i = 0
    · obtain ⟨q,hq,hb⟩ := ih (fun hz => h ⟨e,hz⟩)
      exact ⟨q,List.mem_cons_of_mem _ hq,hb⟩
    · exact ⟨r,List.mem_cons_self,e⟩

namespace Group

/-- Overlapping markers retain their common lanes only once. -/
def selected (g : Group) : List Entry :=
  ((List.finRange g.dst.count).filter (fun i => byte (marker g.refs) i.val != 0)).map
    (fun i => g.dst.entry i.val)

def count (g : Group) : Nat :=
  Sparse.markedBytes ⟨g.dst, 0, [], marker g.refs⟩

theorem length (g : Group) : g.selected.length = g.count := by
  rw [selected,List.length_map]
  exact Sparse.markedBytesEq ⟨g.dst, 0, [], marker g.refs⟩

theorem sublist (g : Group) : g.selected.Sublist g.dst.entries :=
  List.filter_sublist.map _

private theorem sourceLane {d : Page} (r : Ref d) (i : Fin d.count)
    (h : byte r.link.marker i.val ≠ 0) : d.entry i.val ∈ r.src.entries := by
  obtain ⟨s,p,rfl,ok⟩ := r
  apply p.inSource ok
  exact List.mem_map.mpr ⟨i,List.mem_filter.mpr ⟨List.mem_finRange i,by simpa using h⟩,rfl⟩

theorem inSource (g : Group) {x : Entry} (hx : x ∈ g.selected) :
    ∃ r ∈ g.refs, x ∈ r.src.entries := by
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
  obtain ⟨r,hr,h⟩ := witness g.refs i.val (by simpa using (List.mem_filter.mp hi).2)
  exact ⟨r,hr,sourceLane r i h⟩

theorem covered {P : Entry → Prop} (g : Group)
    (h : ∀ r ∈ g.refs, ∀ x ∈ r.src.entries, P x) : ∀ x ∈ g.selected, P x := by
  intro x hx
  obtain ⟨r,hr,hs⟩ := g.inSource hx
  exact h r hr x hs

end Group

def entries (gs : List Group) : List Entry := gs.flatMap Group.selected

theorem length (gs : List Group) : (entries gs).length = (gs.map Group.count).sum := by
  simp only [entries,List.length_flatMap,Group.length]

theorem sublist (gs : List Group) :
    (entries gs).Sublist ((gs.map Group.dst).flatMap Page.entries) := by
  induction gs with
  | nil => exact List.Sublist.refl []
  | cons g gs ih => exact g.sublist.append ih

theorem covered {P : Entry → Prop} (gs : List Group)
    (h : ∀ g ∈ gs, ∀ r ∈ g.refs, ∀ x ∈ r.src.entries, P x) :
    ∀ x ∈ entries gs, P x := by
  intro x hx
  obtain ⟨g,hg,hx⟩ := List.mem_flatMap.mp hx
  exact g.covered (h g hg) x hx

end Fto.Physical.KeyBatch.Combined
