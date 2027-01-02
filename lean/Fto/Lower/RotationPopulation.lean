import Fto.Lower.FullPopulation
import Fto.Lower.NativeRotation
import Fto.Frames

namespace Fto.Lower.RotationPopulation
open LegalCoordinates LegalEdges NativeRotation ExitMenu.Fibre
set_option maxHeartbeats 1000000

abbrev Index := Fin 31408133379194880000000
def pinned (s : Position) := row s.val 0 = 24

def rotate (r : Fin 12) (s : Position) : Position := ⟨image r s.val,by
  obtain ⟨w,h⟩ := s.property
  rw [← h,← FTOSymmetryTransport.run_map _ _ (commute r)]
  exact legal_run (Physical.Frames.reachable r) _⟩

def marker (r : Fin 12) : Fin 12 := Fin.ofNat 12 ((rot (inv r) (site 0)).val - 24)

theorem markerSite : ∀ r, site (marker r) = rot (inv r) (site 0) := by decide +kernel
theorem markerInj : ∀ r t, marker r = marker t → r = t := by decide +kernel

theorem marked (s : Position) (r : Fin 12) (h : pinned s) :
    row (rotate r s).val (marker r) = 24 := by
  change s.val (rot r (site (marker r))) = 24
  rw [markerSite,rot_inverse]
  exact h

theorem separate {s t : Position} (hs : pinned s) (ht : pinned t) {r u : Fin 12}
    (eq : rotate r s = rotate u t) : r = u ∧ s = t := by
  have h := marked t u ht
  rw [← eq] at h
  have e := markerInj r u (legal_injective (rotate r s).property ((marked s r hs).trans h.symm))
  subst u
  refine ⟨rfl,Subtype.ext ?_⟩
  exact (roundTrip r s.val).symm.trans
    ((congrArg (fun x : Position => image (inv r) x.val) eq).trans (roundTrip r t.val))

theorem pinnedBank : ∃ f : Index → Position, Function.Injective f ∧ ∀ i, pinned (f i) := by
  obtain ⟨b,hb,keep⟩ := EdgeLadder.stage1 ⟨solved,⟨[],rfl⟩⟩
  let a := fun i : Index => (⟨i.val / 1573679923200000,by omega⟩ : Fin 19958400)
  let c := fun i : Index => (⟨i.val % 1573679923200000,by omega⟩ : Fin 1573679923200000)
  let g := fun i => CornerLadder.exactRow (b (a i)) (c i)
  let f := fun i => Classical.choose (g i)
  have h := fun i => Classical.choose_spec (g i)
  refine ⟨f,?_,?_⟩
  · intro i j eq
    have ha := congrArg Fin.val (hb ((h i).1.symm.trans
      ((congrArg (fun x : Position => row x.val) eq).trans (h j).1)))
    have hc := congrArg Fin.val ((h i).2.1.symm.trans
      ((congrArg (fun x => index (key x)) eq).trans (h j).2.1))
    dsimp only [a,c] at ha hc
    apply Fin.ext
    omega
  · intro i
    exact (congrFun (h i).1 0).trans ((keep _ 0 (by simp)).trans (solved_row 0))

#print axioms pinnedBank
end Fto.Lower.RotationPopulation

namespace Fto.Lower.RotationPopulation
open LegalCoordinates NativeRotation

noncomputable def rep := Classical.choose pinnedBank
theorem pin (i : Index) : pinned (rep i) := (Classical.choose_spec pinnedBank).2 i

def block (n : EdgeLadder.Index) : Index := ⟨n.val / 12,by omega⟩
def frame (n : EdgeLadder.Index) : Fin 12 := ⟨n.val % 12,by omega⟩
noncomputable def expanded (n : EdgeLadder.Index) := rotate (frame n) (rep (block n))

theorem noOverlap : Function.Injective expanded := by
  intro i j eq
  obtain ⟨hf,hr⟩ := separate (pin (block i)) (pin (block j)) eq
  have a := congrArg Fin.val hf
  have b := congrArg Fin.val ((Classical.choose_spec pinnedBank).1 hr)
  dsimp only [frame,block] at a b
  apply Fin.ext
  omega

theorem complete (s : Position) : ∃ i r, rotate r (rep i) = s := by
  let code := fun t => Classical.choose (EdgeLadder.exactPopulation.2 t)
  have dec : ∀ t, EdgeLadder.entry (code t) = t :=
    fun t => Classical.choose_spec (EdgeLadder.exactPopulation.2 t)
  have inj : Function.Injective (fun n => code (expanded n)) := by
    intro i j h
    apply noOverlap
    exact (dec _).symm.trans ((congrArg EdgeLadder.entry h).trans (dec _))
  obtain ⟨n,hn⟩ := CornerLadder.onto _ inj (code s)
  exact ⟨block n,frame n,(dec _).symm.trans ((congrArg EdgeLadder.entry hn).trans (dec _))⟩

theorem unique {i j : Index} {r u : Fin 12} (h : rotate r (rep i) = rotate u (rep j)) :
    i = j ∧ r = u := by
  obtain ⟨a,b⟩ := separate (pin i) (pin j) h
  exact ⟨(Classical.choose_spec pinnedBank).1 b,a⟩

theorem reducedCoverage (k : Nat) : upper k ↔ ∀ i, within (rep i).val k := by
  constructor
  · exact fun h i => h _ (rep i).property
  · intro h s hs
    obtain ⟨i,r,eq⟩ := complete ⟨s,hs⟩
    have hw : within (rotate r (rep i)).val k := (within_rotation r _ _).mpr (h i)
    rwa [eq] at hw

#print axioms complete
#print axioms unique
#print axioms reducedCoverage
end Fto.Lower.RotationPopulation

namespace Fto.Lower.RotationPopulation
open LegalCoordinates LegalEdges NativeRotation

/-- Read just the edge labels. Fallback is unreachable on legal inputs. -/
def orientation (s : State) : Fin 12 :=
  ((List.finRange 12).find? (fun r => row s (marker r) == 24)).getD 0

theorem readFrame (s : Position) (hs : pinned s) (r : Fin 12) :
    orientation (rotate r s).val = r := by
  have eq : (fun u => row (rotate r s).val (marker u) == 24) = (fun u => u == r) := by
    funext u
    by_cases h : u = r
    · subst u; simp [marked s r hs]
    · have ne : row (rotate r s).val (marker u) ≠ 24 := by
        intro hit
        exact h (markerInj u r (legal_injective (rotate r s).property
          (hit.trans (marked s r hs).symm)))
      rw [beq_eq_false_iff_ne.mpr ne,beq_eq_false_iff_ne.mpr h]
  unfold orientation
  rw [eq]
  exact (by decide +kernel : ∀ t : Fin 12,
    ((List.finRange 12).find? (fun u => u == t)).getD 0 = t) r

def normalize (s : Position) := rotate (inv (orientation s.val)) s

theorem normalize_rotate (s : Position) (hs : pinned s) (r : Fin 12) :
    normalize (rotate r s) = s := by
  unfold normalize
  rw [readFrame s hs]
  exact Subtype.ext (roundTrip r _)

theorem representative (s : Position) : ∃ i, normalize s = rep i := by
  obtain ⟨i,r,rfl⟩ := complete s
  exact ⟨i,normalize_rotate _ (pin i) r⟩

theorem normalize_iff (s t : Position) :
    normalize s = normalize t ↔ ∃ r, rotate r s = t := by
  obtain ⟨i,a,rfl⟩ := complete s
  obtain ⟨j,b,rfl⟩ := complete t
  rw [normalize_rotate _ (pin i),normalize_rotate _ (pin j)]
  constructor
  · intro h
    rw [h]
    refine ⟨next (inv a) b,Subtype.ext ?_⟩
    funext p
    change (rep j).val (rot a (rot (next (inv a) b) p)) = (rep j).val (rot b p)
    rw [← rot_comp,rot_inverse]
  · rintro ⟨r,h⟩
    have comp : rotate (next a r) (rep i) = rotate r (rotate a (rep i)) := by
      apply Subtype.ext
      funext p
      exact congrArg (rep i).val (rot_comp a r p).symm
    exact congrArg rep (unique (comp.trans h)).1

#print axioms normalize_iff
#print axioms representative
end Fto.Lower.RotationPopulation
