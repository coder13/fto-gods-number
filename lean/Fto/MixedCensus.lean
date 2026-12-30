import Fto.LongPaired
import Fto.FastMixed
import Fto.DuoCensus.Link

namespace Fto.Physical.KeyBatch.MixedCensus
open Algebra Sliced TwoAnchor

structure Cert where
  dst : Page
  marker : Nat
  sound : ∀ i : Fin dst.count, byte marker i.val ≠ 0 → LongFamily.solves23 (dst.entry i.val)

def initial (t : Duo) (hm : t.main.goodAt 13 = true) (ha : t.alt.goodAt 13 = true) : Cert :=
  ⟨t.main, LongPaired.marker t, LongPaired.sound t hm ha⟩

private theorem linked {u : Duo} (hu : FastMixed.check u = true)
    (l : DuoCensus.Link u.main) {dst : Page} (eq : l.dst = dst) (ok : l.ok = true)
    (i : Fin dst.count) (h : byte l.marker i.val ≠ 0) :
    LongFamily.solves23 (dst.entry i.val) := by
  subst dst
  have mem : l.dst.entry i.val ∈ u.main.entries := by
    apply l.inSource ok
    exact List.mem_map.mpr ⟨i, List.mem_filter.mpr ⟨List.mem_finRange i, by simpa using h⟩, rfl⟩
  obtain ⟨j, _, e⟩ := List.mem_map.mp mem
  rw [← e]
  exact FastMixed.sound hu j

/-- A lane covered by multiple witnesses contributes only once. -/
def extend (base : Cert) (u : Duo) (hu : FastMixed.check u = true)
    (l : DuoCensus.Link u.main) (eq : l.dst = base.dst) (ok : l.ok = true) : Cert :=
  ⟨base.dst, base.marker ||| l.marker, by
    intro i h
    by_cases e : byte base.marker i.val = 0
    · apply linked hu l eq ok i
      have d : byte (base.marker ||| l.marker) i.val =
          byte base.marker i.val ||| byte l.marker i.val := by
        simp only [byte, Nat.shiftRight_or_distrib, show 256 = 2^8 from rfl, Nat.or_mod_two_pow]
      rwa [d, e, Nat.zero_or] at h
    · exact base.sound i e⟩

namespace Cert

def selected (c : Cert) : List Entry :=
  ((List.finRange c.dst.count).filter (fun i => byte c.marker i.val != 0)).map
    (fun i => c.dst.entry i.val)

def count (c : Cert) : Nat :=
  Sparse.markedBytes ⟨c.dst, 0, [], c.marker⟩

theorem length (c : Cert) : c.selected.length = c.count := by
  rw [selected, List.length_map]
  exact Sparse.markedBytesEq ⟨c.dst, 0, [], c.marker⟩

theorem sublist (c : Cert) : c.selected.Sublist c.dst.entries :=
  List.filter_sublist.map _

theorem solved (c : Cert) : ∀ x ∈ c.selected, LongFamily.solves23 x := by
  intro x hx
  obtain ⟨i, hi, rfl⟩ := List.mem_map.mp hx
  exact c.sound i (by simpa using (List.mem_filter.mp hi).2)

end Cert

def entries (cs : List Cert) := cs.flatMap Cert.selected

theorem length (cs : List Cert) : (entries cs).length = (cs.map Cert.count).sum := by
  simp only [entries, List.length_flatMap, Cert.length]

theorem sublist (cs : List Cert) :
    (entries cs).Sublist ((cs.map Cert.dst).flatMap Page.entries) := by
  induction cs with
  | nil => exact List.Sublist.refl []
  | cons c cs ih => exact c.sublist.append ih

theorem solved (cs : List Cert) : ∀ x ∈ entries cs, LongFamily.solves23 x := by
  intro x hx
  obtain ⟨c, _, hx⟩ := List.mem_flatMap.mp hx
  exact c.solved x hx

end Fto.Physical.KeyBatch.MixedCensus
