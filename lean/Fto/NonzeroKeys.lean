import Fto.LongList

namespace Fto.Physical.KeyBatch.NonzeroKeys
open Algebra Coverage
set_option maxHeartbeats 6000000
set_option maxRecDepth 8192

def longKey (x : Entry) := Family.required .fifteen x.1 = true ∧ balanced x.2

/-- Keep the pages of rings 12–26. Membership and length are checked
from the actual pages, without counting the discarded solved ring. -/
def retained := LongFamily.pages.drop 24
def known := retained.flatMap Page.entries

theorem size : known.length = 1628054 := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [known, List.length_flatMap]
  simp only [len]
  decide +kernel

theorem unique : known.Nodup := by
  have h := LongFamily.unique
  unfold LongFamily.keys at h
  rw [← List.take_append_drop 24 LongFamily.pages, List.flatMap_append] at h
  exact (List.nodup_append.mp h).2.1

theorem sound (x : Entry) (hx : x ∈ known) : longKey x ∧ LongFamily.solves23 x := by
  have labels : retained.all (fun p => Family.required .fifteen p.ring) = true := by
    decide +kernel
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp hx
  have h := LongFamily.full x (List.mem_flatMap.mpr ⟨p,List.mem_of_mem_drop hp,he⟩)
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact ⟨⟨List.all_eq_true.mp labels p hp,h.1.2⟩,h.2⟩

theorem outside (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, longKey y ∧ y ∉ known) : ys.length ≤ 3915946 := by
  have sep : (known ++ ys).Nodup := by
    refine List.nodup_append.mpr ⟨unique,nd,?_⟩
    rintro x hx y hy rfl
    exact (bad x hy).2 hx
  have h := fifteenBound _ sep (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact (sound x h).1
    exact (bad x h).1)
  rw [List.length_append,size] at h
  omega

def Remaining : Prop :=
  ∀ x : Entry, longKey x → x ∉ known → LongFamily.solves23 x

theorem close (rest : Remaining) : ∀ x : Entry, longKey x → LongFamily.solves23 x := by
  intro x hx
  by_cases h : x ∈ known
  · exact (sound x h).2
  · exact rest x hx h

end Fto.Physical.KeyBatch.NonzeroKeys
