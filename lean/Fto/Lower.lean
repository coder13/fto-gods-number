import Fto.Lower.Check
import Fto.Lower.Stabilizer
import Fto.Lower.Shards
import Fto.Lower.Packed

/-! Lower-bound search interface in the native 12-frame metric.
See lower/LEAN.md for the correspondence and outstanding obligations. -/
namespace Fto.Lower

/-- Use a separate lookup per radius. Pass through when no table is needed. -/
def filters {α : Type} (score : State → α) (lookup : Nat → (α → Prop) → Prop)
    (radius : Nat) : Gate :=
  fun d b => if 0 < d ∧ d ≤ radius then lookup d (images score b) else True

theorem filters_safe {α : Type} {score : State → α} {lookup : Nat → (α → Prop) → Prop}
    {radius : Nat}
    (built : ∀ d, 0 < d → d ≤ radius → Seeded (fun b => lookup d (images score b)) d) :
    Safe (filters score lookup radius) := by
  apply safe_filters
  intro d
  by_cases h : 0 < d ∧ d ≤ radius
  · right
    have e : filters score lookup radius d = fun b => lookup d (images score b) := by
      funext b
      simp [filters,h]
    rw [e]
    exact ⟨stable_images score (lookup d), d, Nat.le_refl _, built d h.1 h.2⟩
  · exact Or.inl (by simp [filters,h])

/-- Complete obligations for the optional first-turn reduction at budget
23. The missing key must remain absent after expanding the raw hits. -/
theorem exclude23_orbit {α : Type} {score : State → α} {lookup : Nat → (α → Prop) → Prop}
    {radius : Nat} {s b : State} {raw : State → Prop}
    (built : ∀ d, 0 < d → d ≤ radius → Seeded (fun x => lookup d (images score x)) d)
    (hb : body s = b) (hs : legal s)
    (root : ∀ r, b = body (Orbit.frame r) → raw (key r []))
    (children : ∀ m, minimal b m →
      Tree (filters score lookup radius) (fun k => raw (step k (inverse m))) 22 (step b m) [])
    (missing : ∀ row gs, raw row → body (transform gs b) = b →
      corners (transform gs row) ≠ corners s) :
    ¬ within s 23 ∧ ¬ upper 23 := by
  have bb : body b = b := by
    rw [← hb]
    funext i
    by_cases e : i.val < 24 <;> simp [body,e]
  have no : ¬ within s 23 := by
    intro h
    have expanded := representative_complete (filters_safe built)
      (minimal_represents bb) root children hs hb h
    obtain ⟨row,gs,hit,fix,e⟩ := expanded_rows expanded
    exact missing row gs hit fix e
  exact ⟨no,fun up => no (up s hs)⟩

end Fto.Lower
