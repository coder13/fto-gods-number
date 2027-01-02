import Std

/-! A body-first orbit schedule is equivalent to full-state orbit ownership.
The corner action must be independent of the body. -/
namespace Fto.Lower.TargetFibre

structure Action (G B C : Type) where
  mul : G → G → G
  one : G
  inv : G → G
  body : G → B → B
  corner : G → C → C
  b1 : ∀ x, body one x = x
  bm : ∀ g h x, body (mul g h) x = body g (body h x)
  cm : ∀ g h x, corner (mul g h) x = corner g (corner h x)
  bi : ∀ g x, body (inv g) (body g x) = x
  ci : ∀ g x, corner (inv g) (corner g x) = x
  br : ∀ g x, body g (body (inv g) x) = x
  cr : ∀ g x, corner g (corner (inv g) x) = x

variable {G B C : Type} (a : Action G B C)

def Same (b : B) (c : C) (d : B) (e : C) : Prop :=
  ∃ g, a.body g b = d ∧ a.corner g c = e

def Fibre (b : B) (c e : C) : Prop :=
  ∃ g, a.body g b = b ∧ a.corner g c = e

/-- Transport both bodies to a common representative. Full-state equivalence
is exactly equivalence under the stabilizer of that representative. -/
theorem fibre_iff (b d z : B) (c e : C) (g h : G)
    (hg : a.body g b = z) (hh : a.body h d = z) :
    Same a b c d e ↔ Fibre a z (a.corner g c) (a.corner h e) := by
  constructor
  · rintro ⟨k, hk, hc⟩
    refine ⟨a.mul h (a.mul k (a.inv g)), ?_, ?_⟩
    · rw [a.bm, a.bm, ← hg, a.bi, hk, hh, hg]
    · rw [a.cm, a.cm, a.ci, hc]
  · rintro ⟨l, hl, hc⟩
    refine ⟨a.mul (a.inv h) (a.mul l g), ?_, ?_⟩
    · rw [a.bm, a.bm, hg, hl, ← hh, a.bi]
    · rw [a.cm, a.cm, hc, a.ci]

/-- Changing the chosen transporter to a body representative changes the
transported corner only within the representative's stabilizer orbit. -/
theorem transporter_independent (b z : B) (c : C) (g h : G)
    (hg : a.body g b = z) (hh : a.body h b = z) :
    Fibre a z (a.corner g c) (a.corner h c) := by
  refine ⟨a.mul h (a.inv g), ?_, ?_⟩
  · rw [a.bm, ← hg, a.bi, hh, hg]
  · rw [a.cm, a.ci]

/-- The two stages of lexicographic minimization. -/
def BodyMin (code : B → Nat) (b : B) : Prop :=
  ∀ g, code b ≤ code (a.body g b)

def CornerMin (code : C → Nat) (b : B) (c : C) : Prop :=
  ∀ g, a.body g b = b → code c ≤ code (a.corner g c)

/-- Two normalized targets in the same full orbit are equal. The
hypotheses allow arbitrary nontrivial stabilizers. -/
theorem normalized_unique (bc : B → Nat) (cc : C → Nat)
    (hb : Function.Injective bc) (hc : Function.Injective cc)
    {b d : B} {c e : C}
    (bmin : BodyMin a bc b) (dmin : BodyMin a bc d)
    (cmin : CornerMin a cc b c) (emin : CornerMin a cc d e)
    (same : Same a b c d e) : b = d ∧ c = e := by
  obtain ⟨k, hk, he⟩ := same
  have hi : a.body (a.inv k) d = b := by rw [← hk, a.bi]
  have bd : b = d := hb (Nat.le_antisymm
    (by simpa only [hk] using bmin k)
    (by simpa only [hi] using dmin (a.inv k)))
  cases bd
  have hic : a.corner (a.inv k) e = c := by rw [← he, a.ci]
  have ce : c = e := hc (Nat.le_antisymm
    (by simpa only [he] using cmin k hk)
    (by simpa only [hic] using emin (a.inv k) hi))
  exact ⟨rfl, ce⟩

private theorem least (P : Nat → Prop) (hp : ∃ n, P n) :
    ∃ n, P n ∧ ∀ m, P m → n ≤ m := by
  classical
  have aux : ∀ n, P n → ∃ m, P m ∧ ∀ k, P k → m ≤ k := by
    intro n
    induction n using Nat.strongRecOn with
    | _ n ih =>
      intro hn
      by_cases h : ∃ k, k < n ∧ P k
      · obtain ⟨k, hk, hp⟩ := h
        exact ih k hk hp
      · refine ⟨n, hn, ?_⟩
        intro k hk
        by_cases hn' : n ≤ k
        · exact hn'
        · exact False.elim (h ⟨k, Nat.lt_of_not_ge hn', hk⟩)
  obtain ⟨n, hn⟩ := hp
  exact aux n hn

/-- Every target has a body-first normalized representative. The witness
is a single full-state transporter, so its corner and body stay aligned. -/
theorem normalized_exists (bc : B → Nat) (cc : C → Nat) (b : B) (c : C) :
    ∃ g, BodyMin a bc (a.body g b) ∧
      CornerMin a cc (a.body g b) (a.corner g c) := by
  classical
  let P : Nat → Prop := fun n => ∃ g, bc (a.body g b) = n
  have hp : ∃ n, P n := ⟨_, a.one, rfl⟩
  obtain ⟨n, ⟨g, hg⟩, hn⟩ := least P hp
  let z := a.body g b
  let u := a.corner g c
  have hz : BodyMin a bc z := by
    intro t
    have ht := hn _ (show P (bc (a.body (a.mul t g) b)) from ⟨_, rfl⟩)
    change bc (a.body g b) = _ at hg
    rw [← hg] at ht
    simpa only [a.bm] using ht
  let Q : Nat → Prop := fun n => ∃ h, a.body h z = z ∧ cc (a.corner h u) = n
  have hq : ∃ n, Q n := ⟨_, a.one, a.b1 z, rfl⟩
  obtain ⟨m, ⟨h, hh, hu⟩, hm⟩ := least Q hq
  refine ⟨a.mul h g, ?_, ?_⟩
  · rw [a.bm, show a.body g b = z from rfl, hh]
    exact hz
  · rw [a.bm, show a.body g b = z from rfl, hh, a.cm]
    intro t ht
    have hs : a.body (a.mul t h) z = z := by rw [a.bm, hh, ht]
    have hmin := hm _
      (show Q (cc (a.corner (a.mul t h) u)) from ⟨_, hs, rfl⟩)
    rw [← hu] at hmin
    simpa only [a.cm] using hmin

/-- A coverage claim invariant under the action need only be proved
on normalized legal targets. This does not discharge those targets. -/
theorem coverage_iff_normal (bc : B → Nat) (cc : C → Nat)
    (legal covered : B → C → Prop)
    (legal_act : ∀ g b c, legal b c → legal (a.body g b) (a.corner g c))
    (covered_act : ∀ g b c, covered b c → covered (a.body g b) (a.corner g c)) :
    (∀ b c, legal b c → covered b c) ↔
    (∀ b c, BodyMin a bc b → CornerMin a cc b c → legal b c → covered b c) := by
  constructor
  · intro h b c _ _ hl
    exact h b c hl
  · intro h b c hl
    obtain ⟨g, hb, hc⟩ := normalized_exists a bc cc b c
    have hp := h _ _ hb hc (legal_act g b c hl)
    have hr := covered_act (a.inv g) _ _ hp
    simpa only [a.bi, a.ci] using hr

end Fto.Lower.TargetFibre
#print axioms Fto.Lower.TargetFibre.fibre_iff
#print axioms Fto.Lower.TargetFibre.transporter_independent
#print axioms Fto.Lower.TargetFibre.normalized_unique
#print axioms Fto.Lower.TargetFibre.normalized_exists
#print axioms Fto.Lower.TargetFibre.coverage_iff_normal
