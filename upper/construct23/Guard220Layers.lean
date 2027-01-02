import Guard219Lift

/-! Variable-cost physical lift for the selective guard construction.
    The partition census is a premise, not a solution certificate. -/
namespace Fto.Construct23.Guard220Layers
open Fto

def near (d : Nat) (p : State → Prop) (s : State) : Prop :=
  ∃ w : List Move, w.length ≤ d ∧ p (run s w)

theorem near_or_left {d : Nat} {p q : State → Prop} {s : State}
    (h : near d p s) : near d (fun x => p x ∨ q x) s := by
  obtain ⟨w,hw,hp⟩ := h
  exact ⟨w,hw,Or.inl hp⟩

theorem near_or_right {d : Nat} {p q : State → Prop} {s : State}
    (h : near d q s) : near d (fun x => p x ∨ q x) s := by
  obtain ⟨w,hw,hq⟩ := h
  exact ⟨w,hw,Or.inr hq⟩

/-- If one-step access to the original guard fails, both side
    partitions are far. Each far side either accesses a selected guard
    in two moves or is its unique exceptional partition. -/
theorem layered_access (g₀ g₁ h₀ h₁ r₀ r₁ e₀ e₁ : State → Prop)
    (s : State)
    (far : ¬ near 1 (fun x => g₀ x ∨ g₁ x) s → r₀ s ∧ r₁ s)
    (side₀ : r₀ s → near 2 h₀ s ∨ e₀ s)
    (side₁ : r₁ s → near 2 h₁ s ∨ e₁ s) :
    near 1 (fun x => g₀ x ∨ g₁ x) s ∨
      near 2 (fun x => h₀ x ∨ h₁ x) s ∨ (e₀ s ∧ e₁ s) := by
  classical
  by_cases h : near 1 (fun x => g₀ x ∨ g₁ x) s
  · exact Or.inl h
  · obtain ⟨hr₀,hr₁⟩ := far h
    rcases side₀ hr₀ with a|a
    · exact Or.inr (Or.inl (near_or_left a))
    rcases side₁ hr₁ with b|b
    · exact Or.inr (Or.inl (near_or_right b))
    · exact Or.inr (Or.inr ⟨a,b⟩)

/-- The three obligations have different charged budgets. -/
theorem upper_of_layers (g h e : State → Prop)
    (solveG : ∀ s, legal s → g s → within s 22)
    (solveH : ∀ s, legal s → h s → within s 21)
    (solveE : ∀ s, legal s → e s → within s 23)
    (access : ∀ s, legal s → near 1 g s ∨ near 2 h s ∨ e s) :
    upper 23 := by
  intro s hs
  rcases access s hs with ⟨w,hw,hg⟩ | ⟨w,hw,hh⟩ | he
  · exact prepend (solveG _ (legal_run hs w) hg) (by omega)
  · exact prepend (solveH _ (legal_run hs w) hh) (by omega)
  · exact solveE s hs he

/-- The side-wise sufficient test implies the costed global result. -/
theorem upper_of_sides (g₀ g₁ h₀ h₁ r₀ r₁ e₀ e₁ : State → Prop)
    (solveG : ∀ s, legal s → (g₀ s ∨ g₁ s) → within s 22)
    (solveH : ∀ s, legal s → (h₀ s ∨ h₁ s) → within s 21)
    (solveE : ∀ s, legal s → (e₀ s ∧ e₁ s) → within s 23)
    (far : ∀ s, legal s → ¬ near 1 (fun x => g₀ x ∨ g₁ x) s → r₀ s ∧ r₁ s)
    (side₀ : ∀ s, legal s → r₀ s → near 2 h₀ s ∨ e₀ s)
    (side₁ : ∀ s, legal s → r₁ s → near 2 h₁ s ∨ e₁ s) :
    upper 23 :=
  upper_of_layers _ _ _ solveG solveH solveE (fun s hs =>
    layered_access _ _ _ _ _ _ _ _ s (far s hs) (side₀ s hs) (side₁ s hs))

/-- Direct form for the native side-partition test. The far sets are
    exactly the complements of the one-turn neighbourhoods. -/
theorem upper_of_side_reach (g₀ g₁ h₀ h₁ e₀ e₁ : State → Prop)
    (solveG : ∀ s, legal s → (g₀ s ∨ g₁ s) → within s 22)
    (solveH : ∀ s, legal s → (h₀ s ∨ h₁ s) → within s 21)
    (solveE : ∀ s, legal s → (e₀ s ∧ e₁ s) → within s 23)
    (side₀ : ∀ s, legal s → ¬ near 1 g₀ s → near 2 h₀ s ∨ e₀ s)
    (side₁ : ∀ s, legal s → ¬ near 1 g₁ s → near 2 h₁ s ∨ e₁ s) :
    upper 23 := by
  apply upper_of_sides g₀ g₁ h₀ h₁
    (fun s => ¬ near 1 g₀ s) (fun s => ¬ near 1 g₁ s) e₀ e₁
    solveG solveH solveE
  · intro s hs h
    exact ⟨fun q => h (near_or_left q), fun q => h (near_or_right q)⟩
  · exact side₀
  · exact side₁

/-- Numeric consequences of the selected side counts, assuming the
    native partition census and 24 distinct color assignments per side.
    These equalities do not certify the census or the solution budgets. -/
theorem selected_arithmetic :
    let n := 15400
    let g := 3073
    let h₀ := 142
    let h₁ := 139
    let guardPairs := n*n - (n-g)*(n-g)
    let selectedPairs := h₀*n + h₁*n - h₀*h₁
    guardPairs * 576 = 49078120896 ∧
      selectedPairs * 576 = 2481213312 ∧
      (guardPairs-selectedPairs) * 576 = 46596907584 ∧
      (n*n-guardPairs) * 576 = 576 * (n-g)*(n-g) := by
  decide +kernel

#print axioms selected_arithmetic
#print axioms upper_of_side_reach
#print axioms upper_of_sides
end Fto.Construct23.Guard220Layers
