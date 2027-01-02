import Fto.Lower.RegionMass

namespace Fto.Lower.RegionMass
open LegalCoordinates LegalSymmetrySchedule RotationPopulation LegalEdges

theorem pinnedRep {s : Position} (p : pinned s) : ∃ i, rep i = s := by
  obtain ⟨i,r,e⟩ := complete s
  have h := marked (rep i) r (pin i)
  rw [e] at h
  have eq := markerInj r 0 (legal_injective s.property
    (h.trans (show row s.val (marker 0) = 24 from p).symm))
  subst r
  have id : rotate 0 (rep i) = rep i := by
    apply Subtype.ext
    funext j
    exact congrArg (rep i).val ((by decide +kernel : ∀ x, NativeRotation.rot 0 x = x) j)
  exact ⟨i,id.symm.trans e⟩

variable {n m : Nat}
abbrev Slot := Fin 1573679923200000

/-- Inner slots can depend on the outer edge, including different masks
of centers and corners per edge. Only within-row injectivity is needed. -/
noncomputable def cell (s : Position) (u : Slot) : Position :=
  Classical.choose (CornerLadder.exactRow s u)

theorem cellRow (s : Position) (u : Slot) : row (cell s u).val = row s.val :=
  (Classical.choose_spec (CornerLadder.exactRow s u)).1

theorem cellSlot (s : Position) (u : Slot) :
    ExitMenu.Fibre.index (ExitMenu.Fibre.key (cell s u)) = u :=
  (Classical.choose_spec (CornerLadder.exactRow s u)).2.1

def panel (b : Fin n → Position) (u : Fin n → Fin m → Slot) : Region :=
  fun x => ∃ i a, rank (cell (b i) (u i a)) = x

theorem panelMass (b : Fin n → Position) (u : Fin n → Fin m → Slot)
    (edges : Function.Injective (fun i => row (b i).val))
    (slots : ∀ i, Function.Injective (u i)) : HasMass (panel b u) (n*m) := by
  apply product (fun i a => rank (cell (b i) (u i a)))
  intro i j a d eq
  have e := rank_injective eq
  have same := edges ((cellRow _ _).symm.trans
    ((congrArg (fun s : Position => row s.val) e).trans (cellRow _ _)))
  subst j
  exact ⟨rfl,slots i ((cellSlot _ _).symm.trans
    ((congrArg (fun s => ExitMenu.Fibre.index (ExitMenu.Fibre.key s)) e).trans (cellSlot _ _)))⟩

theorem panelSound (b : Fin n → Position) (u : Fin n → Fin m → Slot)
    (fixed : ∀ i, pinned (b i)) {k}
    (w : ∀ i a, within (cell (b i) (u i a)).val k) : Sound (panel b u) k := by
  rintro _ ⟨i,a,rfl⟩
  obtain ⟨j,e⟩ := pinnedRep (s := cell (b i) (u i a))
    ((congrFun (cellRow _ _) 0).trans (fixed i))
  exact ⟨j,congrArg rank e,by rw [e]; exact w i a⟩

theorem schedule :
    ∃ b : Fin 19958400 → Position, (∀ i, pinned (b i)) ∧
      Function.Injective (fun i => row (b i).val) ∧
      ∀ k, upper k ↔ ∀ i u, within (cell (b i) u).val k := by
  obtain ⟨b,edges,h⟩ := EdgeLadder.stage1 ⟨solved,⟨[],rfl⟩⟩
  have p : ∀ i, pinned (b i) := fun i => (h i 0 (by simp)).trans (solved_row 0)
  refine ⟨b,p,edges,fun k => ⟨fun w i u => w _ (cell (b i) u).property,?_⟩⟩
  intro w
  exact sufficient (panelMass b (fun _ => id) edges (fun _ _ _ e => e))
    (panelSound b (fun _ => id) p w)

#print axioms schedule
#print axioms panelSound
#print axioms panelMass
end Fto.Lower.RegionMass
