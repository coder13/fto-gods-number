import Fto.Lower.Orbit

/-! A family graph may omit arbitrary turns and entire bodies. The only
obligation on each recorded arc is a move and a valid transporter. -/
namespace Fto.Lower.FamilyReach

variable {I : Type} (row : I → State) (arc : I → I → Prop)
    (seed : Nat → I → Prop)

def Valid := ∀ i j, arc i j → ∃ m, Bounded (step (row i) m) ∧ Related (step (row i) m) (row j)

def Seen : Nat → I → Prop
  | 0, i => seed 0 i
  | d+1, i => seed (d+1) i ∨ Seen d i ∨ ∃ j, arc i j ∧ Seen d j

def Fresh (d : Nat) (i : I) :=
  Seen arc seed d i ∧ ∀ e, e+1 = d → ¬ Seen arc seed e i

/-- It suffices to send each newly admitted row once, even when a
shorter route supersedes a seed scheduled for a later layer. -/
theorem frontier (d : Nat) (i : I) :
    Seen arc seed (d+1) i ↔
    seed (d+1) i ∨ Seen arc seed d i ∨ ∃ j, arc i j ∧ Fresh arc seed d j := by
  rw [Seen]
  constructor
  · rintro (s | old | ⟨j,hj,h⟩)
    · exact .inl s
    · exact .inr (.inl old)
    · by_cases f : Fresh arc seed d j
      · exact .inr (.inr ⟨j,hj,f⟩)
      · right; left
        cases d with
        | zero => exact False.elim (f ⟨h,fun e a => by omega⟩)
        | succ d =>
          by_cases earlier : Seen arc seed d j
          · rw [Seen]
            exact .inr (.inr ⟨j,hj,earlier⟩)
          · exact False.elim (f ⟨h,fun e a => by
              have : e = d := by omega
              exact this.symm ▸ earlier⟩)
  · rintro (s | old | ⟨j,hj,h,_⟩)
    · exact .inl s
    · exact .inr (.inl old)
    · exact .inr (.inr ⟨j,hj,h⟩)

theorem sound (arcs : Valid row arc)
    (checked : ∀ d i, seed d i → within (row i) d)
    (d : Nat) (i : I) (hit : Seen arc seed d i) : within (row i) d := by
  induction d generalizing i with
  | zero => exact checked 0 i (by simpa [Seen] using hit)
  | succ d ih =>
    rw [Seen] at hit
    rcases hit with s | old | ⟨j,hj,h⟩
    · exact checked _ i s
    · exact weaken (ih i old) (by omega)
    · obtain ⟨m,b,r⟩ := arcs i j hj
      have transfer : within (step (row i) m) d :=
        Orbit.expand (P := (· = row j)) (fun x e => e.symm ▸ ih j h) _ (symm b r)
      exact prepend (u := [m]) transfer (by simp; omega)

/-- Once all the orientations of the source group are covered, the
destination only needs an arc for each row. The chosen arcs may differ. -/
theorem whole {A B : Type} (d : Nat) (dst : A → I) (src : B → I)
    (links : ∀ a, ∃ b, arc (dst a) (src b))
    (full : ∀ b, Seen arc seed d (src b)) :
    ∀ a, Seen arc seed (d+1) (dst a) := by
  intro a
  obtain ⟨b,h⟩ := links a
  rw [Seen]
  exact .inr (.inr ⟨src b,h,full b⟩)

/-! Each route pulls a destination corner back to an anchor corner.
Only positive claims about the complement of the holes are needed. -/
section Exceptions
variable {C R : Type} (pull : R → C → I) (hole : I → Prop)

def Residual (x : C) := ∀ r, hole (pull r x)

theorem reuse {r s : R} (h : I → I)
    (preserve : ∀ i, hole (h i) ↔ hole i)
    (transport : ∀ x, pull r x = h (pull s x)) (x : C) :
    hole (pull r x) ↔ hole (pull s x) := by
  rw [transport, preserve]

theorem intersect (r : R) (x : C) :
    Residual pull hole x ↔ hole (pull r x) ∧
      ∀ s, s ≠ r → hole (pull s x) := by
  constructor
  · exact fun h => ⟨h r, fun s _ => h s⟩
  · intro h s
    by_cases e : s = r
    · exact e.symm ▸ h.1
    · exact h.2 s e

theorem resolve (dst : C → State) (d : Nat)
    (covered : ∀ i, ¬ hole i → within (row i) d)
    (prefixRoute : ∀ r x, ∃ u : List Move, u.length ≤ 2 ∧
       Bounded (run (dst x) u) ∧ Related (run (dst x) u) (row (pull r x)))
    (x : C) (ok : ¬ Residual pull hole x) : within (dst x) (d+2) := by
  apply Classical.byContradiction
  intro fail
  apply ok
  intro r
  apply Classical.byContradiction
  intro clear
  obtain ⟨u,le,b,rel⟩ := prefixRoute r x
  have transfer : within (run (dst x) u) d :=
    Orbit.expand (P := (· = row (pull r x))) (fun y e => e.symm ▸ covered _ clear)
      _ (symm b rel)
  exact fail (prepend transfer (by omega))
end Exceptions

#print axioms reuse
#print axioms intersect
#print axioms resolve
#print axioms sound
#print axioms frontier
#print axioms whole

end Fto.Lower.FamilyReach
