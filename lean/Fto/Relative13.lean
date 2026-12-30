import Fto.HA

namespace Fto.Relative13
open Fto.Algebra Fto.Shell
attribute [local irreducible] page

/-- The two possible corner rows of the primary anchor's tails,
    as seen from the alternate anchor, are full at depth nine. -/
def check (u v : List Shift) (a b : Index) : Bool :=
  let r := cWord (back v ++ u)
  decide (∀ i, perm a i = r i ∧ perm b i = r (Algebra.flip i)) &&
  decide (∀ e : Edge, (reach a).testBit (addr 9 e) = true ∧
                        (reach b).testBit (addr 9 e) = true)

theorem tailCorner {w : List Shift} (h : isTail w) :
    cWord w = id ∨ cWord w = Algebra.flip := by
  obtain ⟨p,hp,hc,_⟩ := h
  rw [hc]
  rcases List.mem_append.mp hp with ha | hb
  · obtain ⟨e,_,rfl⟩ := List.mem_map.mp ha
    exact Or.inl first
  · obtain ⟨e,_,rfl⟩ := List.mem_map.mp hb
    exact Or.inr flipped

/-- A 12-move primary anchor and a compatible 13-move alternate
    certify a 22-move bound throughout the class-A orbit. -/
theorem twoAnchors (s : State) (u v : List Shift) {a b : Index}
    (ok : check u v a b = true)
    (hu : within (run s (u.map move)) 12)
    (hv : within (run s (v.map move)) 13) (w : List Shift) :
    within (run s (w.map move)) 22 := by
  rcases HA.sparseAnchor _ hu (back u ++ w) with ht | done
  · simp only [check, Bool.and_eq_true, decide_eq_true_eq] at ok
    let path := (back v ++ u) ++ (back u ++ w)
    have route : ∃ x : List Shift, x.length ≤ 9 ∧ cWord x = cWord path ∧
        eWord x = eWord path := by
      have eq : cWord path = cWord (back v ++ u) ∘ cWord (back u ++ w) := c_append _ _
      rw [eq]
      rcases tailCorner ht with h | h
      · rw [h, ← show perm a = cWord (back v ++ u) ∘ id from funext fun i => (ok.1 i).1]
        exact witness HA.valid 9 (by decide) a _ (ok.2 _).1
      · rw [h, ← show perm b = cWord (back v ++ u) ∘ Algebra.flip from funext fun i => (ok.1 i).2]
        exact witness HA.valid 9 (by decide) b _ (ok.2 _).2
    have done := via _ hv path route
    simpa only [path,List.map_append,run_append,run_back] using done
  · simpa only [List.map_append,run_append,run_back] using done

end Fto.Relative13
