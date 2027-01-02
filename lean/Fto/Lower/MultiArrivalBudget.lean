import Std

/-! Budgeted unions of translated checkerboard balls. The physical
identification of a block with its action group and the distance table
are separate obligations. No freeness assumption is hidden in this file. -/
namespace Fto.Lower.MultiArrivalBudget

variable {H : Type}

def covered (d : H → H → Nat) (es : List (H × Nat)) (x : H) (budget : Nat) : Prop :=
  ∃ e ∈ es, e.2 + d e.1 x ≤ budget

def holes (d : H → H → Nat) (es : List (H × Nat)) (x : H) (budget : Nat) : Prop :=
  ∀ e ∈ es, budget < e.2 + d e.1 x

theorem complement (d : H → H → Nat) (es : List (H × Nat)) (x : H) (n : Nat) :
    holes d es x n ↔ ¬ covered d es x n := by
  classical
  simp only [holes, covered, not_exists, not_and, Nat.not_le]

theorem append_union (d : H → H → Nat) (a b : List (H × Nat)) (x : H) (n : Nat) :
    covered d (a++b) x n ↔ covered d a x n ∨ covered d b x n := by
  simp only [covered, List.mem_append]
  constructor
  · rintro ⟨e, h | h, k⟩
    · exact Or.inl ⟨e,h,k⟩
    · exact Or.inr ⟨e,h,k⟩
  · rintro (⟨e,h,k⟩ | ⟨e,h,k⟩)
    · exact ⟨e,Or.inl h,k⟩
    · exact ⟨e,Or.inr h,k⟩

theorem dominated (d : H → H → Nat) (es : List (H × Nat))
    (h : H) (a b : Nat) (le : a ≤ b) (x : H) (n : Nat) :
    covered d ((h,b)::(h,a)::es) x n ↔ covered d ((h,a)::es) x n := by
  constructor
  · rintro ⟨e,he,ce⟩
    simp only [List.mem_cons] at he
    rcases he with eq | eq | he
    · subst e
      exact ⟨(h,a),by simp,by simpa using (Nat.le_trans (Nat.add_le_add_right le _) ce)⟩
    · exact ⟨e,by simp [eq],ce⟩
    · exact ⟨e,by simp [he],ce⟩
  · rintro ⟨e,he,ce⟩
    exact ⟨e,by simp only [List.mem_cons] at *; exact Or.inr he,ce⟩

theorem transport (d : H → H → Nat) (es fs : List (H × Nat))
    (f : H → H) (iso : ∀ a b, d (f a) (f b) = d a b)
    (closed : ∀ h c, (f h,c) ∈ fs ↔ (h,c) ∈ es)
    (onto : ∀ h, ∃ a, f a = h) (x : H) (n : Nat) :
    covered d fs (f x) n ↔ covered d es x n := by
  constructor
  · rintro ⟨⟨h,c⟩,hm,hc⟩
    obtain ⟨a,rfl⟩ := onto h
    exact ⟨(a,c),(closed a c).mp hm,by simpa [iso] using hc⟩
  · rintro ⟨⟨h,c⟩,hm,hc⟩
    exact ⟨(f h,c),(closed h c).mpr hm,by simpa [iso] using hc⟩

#print axioms complement
#print axioms append_union
#print axioms dominated
#print axioms transport
end Fto.Lower.MultiArrivalBudget
