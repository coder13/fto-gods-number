import PhysicalTipPairs
import GuardInterleaved

/-! Reuse a labelled-body-fixed corner bank after mixed-piece certificates. -/
namespace Fto.Construct23.MixedCornerBank
open Fto Fto.Fibre Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion
open Fto.Construct23.PhysicalTipPairs

def pull : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (pull w i)

theorem read_pull (s : State) (w : List Move) (i : Site) :
    run s w i = s (pull w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

def fixed (w : List Move) : Prop := ∀ i : Site, 24 ≤ i.val → pull w i = i

theorem base_fixed (s : State) (w : List Move) (h : fixed w) :
    sameBase (run s w) s := by
  intro i hi
  rw [read_pull, h i hi]

/-- The base certificates may be mixed-piece routes. Their actual bodies
    must be distinct. The bank is checked only once on solved corners. -/
theorem injective {X Y : Type} (base : X → State) (legalBase : ∀ x, legal (base x))
    (baseSep : ∀ a b, sameBase (base a) (base b) → a = b)
    (bank : Y → List Move) (fix : ∀ y, fixed (bank y))
    (separate : ∀ a b, sameCorners (run solved (bank a)) (run solved (bank b)) → a = b) :
    Function.Injective (fun z : X × Y => run (base z.1) (bank z.2)) := by
  rintro ⟨a,i⟩ ⟨b,j⟩ eq
  have eb : sameBase (base a) (base b) :=
    fun p hp => ((base_fixed _ _ (fix i) p hp).symm).trans
      ((congrFun eq p).trans (base_fixed _ _ (fix j) p hp))
  have e : a = b := baseSep a b eb
  subst b
  have f : i = j := right_from_solved (base a) (legalBase a) bank separate eq
  subst j
  rfl

/-- Actual bank word length is charged after the mixed certificate. -/
theorem covered {s : State} {d : Nat} (h : within s d) (w : List Move) :
    within (run s w) (w.length + d) := by
  obtain ⟨v,hv,hg⟩ := h
  refine ⟨back w ++ v, ?_, ?_⟩
  · rw [List.length_append, back_length]
    omega
  · rw [run_append, undo]
    exact hg

theorem family {X Y : Type} (base : X → State) (legalBase : ∀ x, legal (base x))
    (baseSep : ∀ a b, sameBase (base a) (base b) → a = b)
    (bank : Y → List Move) (fix : ∀ y, fixed (bank y))
    (separate : ∀ a b, sameCorners (run solved (bank a)) (run solved (bank b)) → a = b)
    (d : X → Nat) (baseSolved : ∀ x, within (base x) (d x))
    (xs : List (X × Y)) (nodup : xs.Nodup) (n : Nat)
    (cost : ∀ z ∈ xs, (bank z.2).length + d z.1 ≤ n) :
    ((xs.map (fun z => run (base z.1) (bank z.2))).Nodup ∧
      (xs.map (fun z => run (base z.1) (bank z.2))).length = xs.length) ∧
      ∀ s ∈ xs.map (fun z => run (base z.1) (bank z.2)), legal s ∧ within s n := by
  refine ⟨⟨Fto.Construct23.GuardCoreOrbit.distinct_images _ _ nodup
    (injective base legalBase baseSep bank fix separate), by simp⟩, ?_⟩
  intro s hs
  obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hs
  exact ⟨legal_run (legalBase _) _,
    weaken (covered (baseSolved _) _) (cost _ hz)⟩

#print axioms injective
#print axioms family
end Fto.Construct23.MixedCornerBank
