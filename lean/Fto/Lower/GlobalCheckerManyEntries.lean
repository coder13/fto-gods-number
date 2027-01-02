import Fto.Lower.FamilyWaveSlice

/-! Distinct aligned entries cannot all miss the same target once their
number exceeds the size of the complete miss list. -/
namespace Fto.Lower.GlobalCheckerManyEntries
open FamilyWaveSlice

private theorem nodupImage {A B : Type} (f : A → B)
    (inj : ∀ a b, f a = f b → a = b) (xs : List A)
    (h : xs.Nodup) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    have ha := (List.nodup_cons.mp h).1
    have ht := (List.nodup_cons.mp h).2
    apply List.nodup_cons.mpr
    refine ⟨?_, ih ht⟩
    intro hm
    obtain ⟨b,hb,eq⟩ := List.mem_map.mp hm
    exact ha ((inj b a eq) ▸ hb)

theorem coverMany {G : Type} (g : Action G) (cost : G → Nat)
    (misses entries : List G) (r : Nat)
    (complete : ∀ x, r < cost x → x ∈ misses)
    (distinct : entries.Nodup) (more : misses.length < entries.length)
    (x : G) : ∃ d ∈ entries, cost (g.mul d x) ≤ r := by
  classical
  apply Classical.byContradiction
  intro h
  have allMiss : ∀ d ∈ entries, g.mul d x ∈ misses := by
    intro d hd
    apply complete
    have hn : ¬ cost (g.mul d x) ≤ r := fun hc => h ⟨d,hd,hc⟩
    omega
  have inj : ∀ a b, g.mul a x = g.mul b x → a = b := by
    intro a b eq
    calc
      a = g.mul (g.mul a x) (g.inv x) := (g.undo a x).symm
      _ = g.mul (g.mul b x) (g.inv x) := congrArg (fun y => g.mul y (g.inv x)) eq
      _ = b := g.undo b x
  have sub : entries.map (fun d => g.mul d x) ⊆ misses := by
    intro y hy
    obtain ⟨d,hd,rfl⟩ := List.mem_map.mp hy
    exact allMiss d hd
  have le := (nodupImage _ inj entries distinct).length_le_of_subset sub
  rw [List.length_map] at le
  omega

theorem finishMany {G : Type} (g : Action G) (cost : G → Nat)
    (misses entries : List G) (r : Nat)
    (complete : ∀ x, r < cost x → x ∈ misses)
    (distinct : entries.Nodup) (more : misses.length < entries.length)
    (target : G → State)
    (transfer : ∀ d ∈ entries, ∀ x, cost (g.mul d x) ≤ r →
      within (target x) 23) :
    ∀ x, within (target x) 23 := by
  intro x
  obtain ⟨d,hd,hc⟩ := coverMany g cost misses entries r complete distinct more x
  exact transfer d hd x hc

end Fto.Lower.GlobalCheckerManyEntries
