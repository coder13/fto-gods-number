import Fto.Lower.PinnedSymmetry
namespace Fto.Lower.PinnedSymmetry
open LegalCoordinates RotationPopulation LegalSymmetrySchedule

theorem pinRelated (s : Position) : Related s (normalize s) := by
  obtain ⟨i,r,rfl⟩ := complete s
  rw [normalize_rotate _ (pin i)]
  apply LegalSymmetrySchedule.symm
  obtain ⟨a,rfl⟩ := allFrames r
  have z : change (rep i) 0 = rep i := by
    apply Subtype.ext
    funext p
    have hp : ∀ j, Symmetry.pos (0,0) j = j := by decide +kernel
    have hc : ∀ j : Fin 60, Symmetry.col (0,0) j.val = j.val := by decide +kernel
    change Symmetry.col (0,0) ((rep i).val (Symmetry.pos (0,0) p)) = _
    rw [hp]
    exact hc ⟨_,Symmetry.legal_labels (rep i).property p⟩
  exact ⟨(a,0),by rw [factor,z]⟩

def keys (s : Position) : List Nat :=
  (List.finRange 48).map (fun c => rank (normalize (change s c)))

theorem memKeys (s : Position) (n : Nat) :
    n ∈ keys s ↔ ∃ t, Related s t ∧ rank (normalize t) = n := by
  constructor
  · intro h
    obtain ⟨c,_,hc⟩ := List.mem_map.mp h
    exact ⟨change s c,⟨(0,c),rfl⟩,hc⟩
  · rintro ⟨t,h,rfl⟩
    obtain ⟨c,hc⟩ := (decomposition s t).mp h
    exact List.mem_map.mpr ⟨c,List.mem_finRange _,congrArg rank hc⟩

theorem populated (s : Position) : keys s ≠ [] := by
  have h := (memKeys s _).mpr ⟨s,LegalSymmetrySchedule.refl s,rfl⟩
  intro e
  rw [e] at h
  contradiction

def key (s : Position) := (keys s).min (populated s)
theorem least (s : Position) :
    key s ∈ keys s ∧ ∀ n ∈ keys s, key s ≤ n :=
  List.min?_eq_some_iff.mp (List.min?_eq_some_min (populated s))

theorem key_le {s t : Position} (h : Related s t) : key s ≤ key t := by
  obtain ⟨u,hu,e⟩ := (memKeys t _).mp (least t).1
  exact (least s).2 _ ((memKeys s _).mpr ⟨u,trans h hu,e⟩)

theorem key_iff (s t : Position) : key s = key t ↔ Related s t := by
  constructor
  · intro eq
    obtain ⟨u,hu,a⟩ := (memKeys s _).mp (least s).1
    obtain ⟨v,hv,b⟩ := (memKeys t _).mp (least t).1
    have e := rank_injective (a.trans (eq.trans b.symm))
    have p := trans hu (pinRelated u)
    rw [e] at p
    exact trans p (LegalSymmetrySchedule.symm (trans hv (pinRelated v)))
  · intro h
    exact Nat.le_antisymm (key_le h) (key_le (LegalSymmetrySchedule.symm h))

theorem transport {s t : Position} (eq : key s = key t) (n : Nat) :
    within s.val n ↔ within t.val n := within_transport ((key_iff s t).mp eq)

#print axioms key_iff
#print axioms transport
end Fto.Lower.PinnedSymmetry
