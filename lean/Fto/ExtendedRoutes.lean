import Fto.ManyRoutes
import Fto.SharedRoutes

namespace Fto.ManyRoutes

/-- Reuse a shared terminal without solving the starting position again. -/
theorem fromShared {s : State} {w : List Move} (hw : w.length ≤ 10)
    (h : Orbit.From (fun t => ∃ i : Fin SharedRoutes.terminals.count,
      t = Sliced.lane SharedRoutes.terminals.start i.val) (run s w)) : accounted s := by
  have ht : ∀ t, (∃ i : Fin SharedRoutes.terminals.count,
      t = Sliced.lane SharedRoutes.terminals.start i.val) → within t 22 := by
    rintro _ ⟨i,rfl⟩
    exact SharedRoutes.finish22 i
  exact Or.inr (Or.inr ⟨w,hw,Orbit.expand ht _ h⟩)

/-- Let the cutoff vary. A short row can use a direct proof or a
shared finish. The caller supplies the route and congestion evidence. -/

theorem beyond {β : Type} [DecidableEq β] (k : Nat) (rows : List State)
    (ends : State → List β) (hard : List β) (cap budget : Nat)
    (unresolved : ∀ s ∈ rows, ¬ within s 32)
    (thin : ∀ s ∈ rows, (ends s).length ≤ k →
      accounted s ∨ ∃ i : Fin SharedRoutes.starts.count,
        s = Sliced.lane SharedRoutes.starts.start i.val)
    (targets : ∀ s ∈ rows, ∀ j ∈ ends s, j ∈ hard)
    (tail : hard.length ≤ 2 * 307422631139)
    (bound : Mass.excess (rows.flatMap ends) hard cap ≤ budget) :
    (k+1) * rows.length ≤ cap * (2 * 307422631139) + budget := by
  have deficit : Mass.shortage (k+1) rows ends ≤ 0 := by
    suffices ∀ rs : List State, (∀ x ∈ rs, x ∈ rows) → Mass.shortage (k+1) rs ends = 0 by
      exact Nat.le_of_eq (this rows (fun _ => id))
    intro rs sub
    induction rs with
    | nil => rfl
    | cons x rs ih =>
      have hx := sub x (by simp)
      have hw : k + 1 ≤ (ends x).length := by
        apply Nat.le_of_not_lt
        intro few
        apply unresolved x hx
        rcases thin x hx (by omega) with ha | ⟨i,rfl⟩
        · exact sound ha
        exact SharedRoutes.start32 i
      specialize ih (fun s hs => sub s (by simp [hs]))
      change k + 1 - (ends x).length + Mass.shortage (k+1) rs ends = 0
      omega
  have hr := Mass.generalIncidence rows ends hard (k+1) cap budget 0 targets deficit tail bound
  have removeZero {a b : Nat} (h : a ≤ b + 0) : a ≤ b := h
  have plain := removeZero hr
  exact plain

end Fto.ManyRoutes
