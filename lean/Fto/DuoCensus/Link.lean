import Fto.Merge
import Fto.MarkedCount

namespace Fto.Physical.KeyBatch.DuoCensus
open Algebra Sliced

/-- Place a slice of the two-anchor source onto selected lanes of a
thirteen-turn page. The marker determines which lanes must match. -/
structure Link (src : Page) where
  dst : Page
  skip : Nat
  low : Nat
  high : Nat
  marker : Nat

namespace Link
variable {src : Page}

def stream (p : Link src) : Stream :=
  ⟨src, src, p.skip, Feed.steps p.dst.count 14 p.low p.high⟩

def selected (p : Link src) : List Entry :=
  ((List.finRange p.dst.count).filter (fun i => byte p.marker i.val != 0)).map
    (fun i => p.dst.entry i.val)

def count (p : Link src) : Nat :=
  Sparse.markedBytes ⟨p.dst, 0, [], p.marker⟩

theorem length (p : Link src) : p.selected.length = p.count := by
  rw [selected, List.length_map]
  exact Sparse.markedBytesEq ⟨p.dst, 0, [], p.marker⟩

def restrict (p : Link src) (x : Nat) : Nat :=
  choose 0 x (mask p.dst.count p.marker 0)

def ok (p : Link src) : Bool :=
  decide (p.dst.ring = src.ring) &&
  (p.restrict (p.stream.tag p.dst.count) == p.restrict (ones p.dst.count)) &&
  decide (∀ j : Tip, p.restrict (p.stream.col p.dst.count j) =
    p.restrict (p.dst.colours.getD j.val 0))

theorem inSource (p : Link src) (ok : p.ok = true) : p.selected ⊆ src.entries := by
  simp only [Link.ok, Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at ok
  intro x hx
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
  have marked : byte p.marker i.val ≠ 0 := by
    simpa using (List.mem_filter.mp hi).2
  have read {a b : Nat} (h : p.restrict a = p.restrict b) :
      byte a i.val = byte b i.val := by
    have e := congrArg (fun x => byte x i.val) h
    simpa only [restrict, byte_choose i.isLt (by decide : 0 < 256), marked, ite_false] using e
  have tag : byte (p.stream.tag p.dst.count) i.val ≠ 0 := by
    rw [read ok.1.2]
    have one := byte_repeat i.isLt (by decide : 1 < 256)
    rw [Nat.mul_one] at one
    rw [one]
    decide
  have eq :
      p.dst.entry i.val = (src.ring, fun j : Tip => byte (p.stream.col p.dst.count j) i.val) := by
    refine Prod.ext ok.1.1 ?_
    funext j
    exact (read (ok.2 j)).symm
  rw [eq]
  exact ((p.stream.member i.isLt tag rfl) : _ ∈ src.entries ∨ _ ∈ src.entries).elim id id

theorem sublist (ps : List (Link src)) :
    (ps.flatMap selected).Sublist ((ps.map dst).flatMap Page.entries) := by
  induction ps with
  | nil => exact List.Sublist.refl []
  | cons p ps ih =>
    simp only [List.flatMap_cons, List.map_cons]
    apply List.Sublist.append _ ih
    exact List.filter_sublist.map _

/-- The selected target lanes are duplicate-free and exhaust the source
page by cardinality. -/
theorem sourceSubset (ps : List (Link src)) (ok : ps.all Link.ok = true)
    (nd : ((ps.map dst).flatMap Page.entries).Nodup)
    (size : (ps.map count).sum = src.count) : src.entries ⊆ (ps.map dst).flatMap Page.entries := by
  have sub := sublist ps
  have picked : (ps.flatMap selected) ⊆ src.entries := by
    intro x hx
    obtain ⟨p,hp,hx⟩ := List.mem_flatMap.mp hx
    exact p.inSource (List.all_eq_true.mp ok p hp) hx
  intro x hx
  apply Classical.byContradiction
  intro miss
  have fresh : x ∉ ps.flatMap selected := fun h => miss (sub.subset h)
  have unique := List.nodup_cons.mpr ⟨fresh,sub.nodup nd⟩
  have bound := unique.length_le_of_subset (List.cons_subset.mpr ⟨hx,picked⟩)
  simp only [List.length_cons, List.length_flatMap, length, size, Page.entries,
    List.length_map, List.length_finRange] at bound
  omega
end Link

structure Bundle where
  source : Page
  links : List (Link source)
  ok : links.all Link.ok = true
  size : (links.map Link.count).sum = source.count

def Bundle.targets (b : Bundle) : List Page := b.links.map Link.dst

theorem bundledSubset (bs : List Bundle)
    (nd : ((bs.flatMap Bundle.targets).flatMap Page.entries).Nodup) :
    ((bs.map Bundle.source).flatMap Page.entries) ⊆
      (bs.flatMap Bundle.targets).flatMap Page.entries := by
  have allUnique : (bs.flatMap (fun b => b.targets.flatMap Page.entries)).Nodup := by
    simpa only [List.flatMap_assoc] using nd
  intro x hx
  obtain ⟨p,hp,hx⟩ := List.mem_flatMap.mp hx
  obtain ⟨b,hb,rfl⟩ := List.mem_map.mp hp
  have unique : (b.targets.flatMap Page.entries).Nodup := by
    apply List.nodup_iff_pairwise_ne.mpr
    exact (List.pairwise_flatMap.mp (List.nodup_iff_pairwise_ne.mp allUnique)).1 b hb
  have hit := Link.sourceSubset b.links b.ok unique b.size hx
  simpa only [List.flatMap_assoc] using
    (List.mem_flatMap.mpr ⟨b,hb,hit⟩ :
      x ∈ bs.flatMap (fun b => b.targets.flatMap Page.entries))

end Fto.Physical.KeyBatch.DuoCensus
