import Std

/-! Costed unions for the corner-action codec. The concrete codec and
histograms are independently checked native inputs. -/
namespace Fto.Lower.CornerCostUnion

def affordable {K G H : Type} (act : K → G → H)
    (ks : List (K × Nat)) (gs : List (G × Nat)) (h : H) (budget : Nat) : Prop :=
  ∃ k ∈ ks, ∃ g ∈ gs, act k.1 g.1 = h ∧ k.2 + g.2 ≤ budget

theorem affordable_append {K G H : Type} (act : K → G → H)
    (ks : List (K × Nat)) (a b : List (G × Nat)) (h : H) (n : Nat) :
    affordable act ks (a ++ b) h n ↔
      affordable act ks a h n ∨ affordable act ks b h n := by
  constructor
  · rintro ⟨k, hk, g, hg, he, hn⟩
    rcases List.mem_append.mp hg with ha | hb
    · exact Or.inl ⟨k, hk, g, ha, he, hn⟩
    · exact Or.inr ⟨k, hk, g, hb, he, hn⟩
  · intro h'
    rcases h' with ha | hb
    · rcases ha with ⟨k, hk, g, hg, he, hn⟩
      exact ⟨k, hk, g, List.mem_append.mpr (Or.inl hg), he, hn⟩
    · rcases hb with ⟨k, hk, g, hg, he, hn⟩
      exact ⟨k, hk, g, List.mem_append.mpr (Or.inr hg), he, hn⟩

/-- For a fixed action and center, retaining the cheaper representative
preserves every affordable output. -/
theorem cheaper_replaces (baseCost cheap expensive n : Nat)
    (hc : cheap ≤ expensive)
    (h : baseCost + expensive ≤ n) : baseCost + cheap ≤ n := by
  omega

theorem min_budget (a b n : Nat) : min a b ≤ n ↔ a ≤ n ∨ b ≤ n := by
  omega

#print axioms affordable_append
#print axioms cheaper_replaces
#print axioms min_budget
end Fto.Lower.CornerCostUnion
