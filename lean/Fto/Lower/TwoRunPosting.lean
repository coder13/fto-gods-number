import Fto.Lower.TwoRunEdge
namespace Fto.Lower.TwoRunPosting

variable {I J A B X : Type}
def Minimum (proj : I → A) (cost : I → Nat) (a : A) (m : Nat) : Prop :=
  (∃ i, proj i = a ∧ cost i = m) ∧ ∀ i, proj i = a → m ≤ cost i

-- A posting is present exactly when the colour bucket is nonempty.
-- Independent attained minima can be combined because the action
-- choices form a Cartesian product before applying the cost filter.
theorem eligible (p : I → A) (q : J → B) (u : I → Nat) (v : J → Nat)
    (a : A) (b : B) (r s k : Nat) (hp : Minimum p u a r) (hq : Minimum q v b s) :
    (∃ i j, p i = a ∧ q j = b ∧ u i + v j ≤ k) ↔ r+s ≤ k := by
  constructor
  · rintro ⟨i,j,hi,hj,h⟩
    exact Nat.le_trans (Nat.add_le_add (hp.2 i hi) (hq.2 j hj)) h
  · intro h
    obtain ⟨i,hi,hu⟩ := hp.1
    obtain ⟨j,hj,hv⟩ := hq.1
    exact ⟨i,j,hi,hj,by rw [hu,hv]; exact h⟩

theorem earliest {n : Nat} (hit : Nat → X → Prop) (x : X) :
    (∃ i, i < n ∧ hit i x) ↔
    ∃ i, i < n ∧ hit i x ∧ ∀ j, j < i → ¬hit j x := by
  constructor
  · induction n with
    | zero => rintro ⟨i,h,_⟩; omega
    | succ n ih =>
      intro h
      by_cases old : ∃ i, i < n ∧ hit i x
      · obtain ⟨i,hi,hx,hj⟩ := ih old
        exact ⟨i,by omega,hx,hj⟩
      · obtain ⟨i,hi,hx⟩ := h
        exact ⟨i,hi,hx,fun j hj h' => old ⟨j,by omega,h'⟩⟩
  · rintro ⟨i,hi,hx,_⟩
    exact ⟨i,hi,hx⟩

theorem unique (hit : Nat → X → Prop) (x : X) (i j : Nat)
    (hi : hit i x) (hj : hit j x)
    (fi : ∀ k, k < i → ¬hit k x) (fj : ∀ k, k < j → ¬hit k x) : i = j := by
  have a : ¬i < j := fun h => fj i h hi
  have b : ¬j < i := fun h => fi j h hj
  omega
-- base is the short supply plus total price excess over the cutoff.
theorem pairedFloor (xs : List Nat) (short : Nat)
    (covers : 1573679923200000 ≤ short + xs.sum)
    (bound : short + (xs.map (fun v => v-202476)).sum ≤ 620821303619260) :
    4706032417 ≤ xs.length := by
  have := TwoRunEdge.price 202476 xs
  omega
#print axioms pairedFloor
#print axioms eligible
#print axioms earliest
#print axioms unique
end Fto.Lower.TwoRunPosting
