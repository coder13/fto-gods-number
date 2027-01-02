import Fto.Symmetry

/-! Closure and reversibility of the concrete 576 move symmetries. -/
namespace Fto.Lower.PhysicalOrbit
open Fto

private def six (k : Orbit.Generator) (s : State) : State :=
  Orbit.act k (Orbit.act k (Orbit.act k (Orbit.act k (Orbit.act k (Orbit.act k s)))))

private theorem posSix : ∀ k i, Orbit.pos k (Orbit.pos k (Orbit.pos k
    (Orbit.pos k (Orbit.pos k (Orbit.pos k i))))) = i := by decide +kernel

private theorem colSix : ∀ k (i : Site), Orbit.col k (Orbit.col k (Orbit.col k
    (Orbit.col k (Orbit.col k (Orbit.col k i.val))))) = i.val := by decide +kernel

private theorem actSix (k : Orbit.Generator) (s : State) (hs : ∀ i, s i < 60) :
    six k s = s := by
  funext i
  change Orbit.col k (Orbit.col k (Orbit.col k (Orbit.col k (Orbit.col k
    (Orbit.col k (s (Orbit.pos k (Orbit.pos k (Orbit.pos k
      (Orbit.pos k (Orbit.pos k (Orbit.pos k i)))))))))))) = s i
  rw [posSix]
  exact colSix k ⟨s i, hs i⟩

theorem reverseStep (k : Orbit.Generator) (s : State) (hs : ∀ i, s i < 60) :
    Orbit.From (· = Orbit.act k s) s := by
  have h0 : Orbit.From (· = Orbit.act k s) (Orbit.act k s) := .start rfl
  have h1 := Orbit.From.change k h0
  have h2 := Orbit.From.change k h1
  have h3 := Orbit.From.change k h2
  have h4 := Orbit.From.change k h3
  have h5 := Orbit.From.change k h4
  change Orbit.From (· = Orbit.act k s) (six k s) at h5
  rwa [actSix k s hs] at h5

theorem actBounded (k : Orbit.Generator) (s : State) (hs : ∀ i, s i < 60) :
    ∀ i, Orbit.act k s i < 60 := by
  have hc : ∀ k (v : Site), Orbit.col k v.val < 60 := by decide +kernel
  intro i
  exact hc k ⟨s (Orbit.pos k i), hs _⟩

theorem chain {s t u : State} (h : Orbit.From (· = s) t)
    (j : Orbit.From (· = t) u) : Orbit.From (· = s) u := by
  induction j with
  | start he => exact he ▸ h
  | change k _ ih => exact .change k ih

theorem bounded {s t : State} (hs : ∀ i, s i < 60)
    (h : Orbit.From (· = s) t) : ∀ i, t i < 60 := by
  induction h with
  | start he => exact he ▸ hs
  | change k _ ih => exact actBounded k _ ih

theorem reverse {s t : State} (hs : ∀ i, s i < 60)
    (h : Orbit.From (· = s) t) : Orbit.From (· = t) s := by
  induction h with
  | start he => exact .start he.symm
  | @change x k h ih =>
    exact chain (reverseStep k x (bounded hs h)) ih

theorem symmetry {s t : State} (hs : ∀ i, s i < 60)
    (h : ∃ a, Symmetry.act a s = t) : ∃ a, Symmetry.act a t = s := by
  obtain ⟨a, ha⟩ := h
  have hr := reverse hs ((Symmetry.orbit_iff hs).mpr ⟨a,ha⟩)
  exact (Symmetry.orbit_iff (bounded hs ((Symmetry.orbit_iff hs).mpr ⟨a,ha⟩))).mp hr

theorem transitivity {s t u : State} (hs : ∀ i, s i < 60)
    (h : ∃ a, Symmetry.act a s = t) (j : ∃ a, Symmetry.act a t = u) :
    ∃ a, Symmetry.act a s = u := by
  have ht := bounded hs ((Symmetry.orbit_iff hs).mpr h)
  exact (Symmetry.orbit_iff hs).mp
    (chain ((Symmetry.orbit_iff hs).mpr h) ((Symmetry.orbit_iff ht).mpr j))

#print axioms reverseStep
#print axioms symmetry
#print axioms transitivity
end Fto.Lower.PhysicalOrbit
