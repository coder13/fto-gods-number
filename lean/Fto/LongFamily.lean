import Fto.ThirteenBase
import Fto.EntranceStep

namespace Fto.Physical.KeyBatch.LongFamily
open Algebra Sliced Coverage

def required (x : Entry) := Family.required .eleven x.1 = false ∧ balanced x.2
def solves23 (x : Entry) :=
  ∀ a : Block, within (run (keyState x.1 x.2) (turns a)) 23

theorem listed {p : Page} (h : p.goodAt 12 = true) (i : Fin p.count) :
    solves23 (p.ring, p.key i) := by
  obtain ⟨a,ha⟩ := p.anchor h i
  intro w
  have ans := Shell.via _ ha (back a ++ w) (Shell.eleven HA.valid (back a ++ w))
  rw [List.map_append,run_append] at ans
  unfold turns at ans
  rw [run_back] at ans
  exact ans

theorem page {p : Page} (h : p.goodAt 12 = true)
    (r : Family.required .eleven p.ring = false) {x : Entry} (hx : x ∈ p.entries) :
    required x ∧ solves23 x := by
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  have h13 : p.goodAt 13 = true := by
    simp only [Page.goodAt, Bool.and_eq_true, decide_eq_true_eq] at h ⊢
    exact ⟨Nat.le.step h.1, h.2⟩
  exact ⟨⟨r, Thirteen.balance h13 i⟩, listed h i⟩

theorem remainingBound (xs ys : List Entry) (nd : xs.Nodup)
    (ok : ∀ x ∈ xs, required x ∧ solves23 x) (ny : ys.Nodup)
    (bad : ∀ y ∈ ys, required y ∧ ¬solves23 y) :
    ys.length ≤ 5913600 - xs.length := by
  have sep : (xs ++ ys).Nodup := by
    refine List.nodup_append.mpr ⟨nd,ny,?_⟩
    intro x hx y hy eq
    subst y
    exact (bad x hy).2 (ok x hx).2
  have bound := sixteenBound _ sep (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact (ok x h).1
    exact (bad x h).1)
  rw [List.length_append] at bound
  omega

theorem closeLong (xs : List Entry) (ok : ∀ x ∈ xs, required x ∧ solves23 x)
    (rest : ∀ x : Entry, required x → x ∉ xs → solves23 x) : Family.Long .eleven := by
  intro k hk b hb
  change solves23 (k,b)
  rcases Classical.em ((k,b) ∈ xs) with h | h
  · exact (ok (k,b) h).2
  exact rest (k,b) ⟨hk,hb⟩ h

/-- Replace the long-family premise by unlisted keys alone. -/
theorem reduce32 (xs : List Entry) (ok : ∀ x ∈ xs, required x ∧ solves23 x)
    (entrance : Family.OneEntrance) (short : Family.Short .eleven)
    (rest : ∀ x : Entry, required x → x ∉ xs → solves23 x) : upper 32 :=
  Family.one32 entrance short (closeLong xs ok rest)

end Fto.Physical.KeyBatch.LongFamily
