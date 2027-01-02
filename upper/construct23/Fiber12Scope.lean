import B03SupplyOutside
import CenterFiberGeneral

namespace Fto.Construct23.Fiber12Scope
open Fto Fto.Lower.LegalCoordinates Fto.Construct23.CenterFiberGeneral
open Fto.Construct23.B03SupplyOutside Fto.Construct23.B03TargetSupply
open Fto.Construct23.B03Predecessors Fto.Construct23.B03Puncture
open Fto.Construct23.Guard221Symmetry

def target : State := run (chosenTarget 16) [2,6,10]

theorem target_scope : legal target ∧ sliceMatch (nativeSlices 12) target := by
  exact ⟨legal_run (chosen_supply 16).1 _, by unfold sliceMatch target; decide +kernel⟩

theorem fiber_scope : ∃ f : CenterFixedFiber.Index →
    Fiber ⟨target, target_scope.1⟩,
    Function.Injective f ∧ ∀ s, ∃ i, f i = s :=
  exact_fiber _

/-- Literal target data keeps the finite center check independent of the
    long construction of the selected legal target. -/
private theorem target_literal : ∀ i : Site,
    target i = ((0x2b2b2a2a2b282924242a2827282727292525262529262624191a23181c1f1b1d2220211e040006020305060001030004050301070402070106050702 : Nat) >>> (8*i.val)) % 256 := by
  unfold target
  decide +kernel

private def centerSite (i : Fin 24) : Site := Fin.ofNat 60 (36 + i.val)

set_option maxHeartbeats 20000000 in
private theorem mismatch : ∀ a : Symmetry.Index, ∃ i : Fin 24,
    Symmetry.act a b03 (centerSite i) ≠ target (centerSite i) := by
  let val := fun (a : Symmetry.Index) (i : Fin 24) =>
    Symmetry.col a (((0x272b2a28272a25242927282b2b282a2426292525242926261c202322181e1f1d211a1b19070503010702060502040006000305060701040204010300 : Nat) >>>
      (8 * (Symmetry.pos a (centerSite i)).val)) % 256)
  let want := fun i : Fin 24 => ((0x2b2b2a2a2b282924242a2827282727292525262529262624191a23181c1f1b1d2220211e040006020305060001030004050301070402070106050702 : Nat) >>>
    (8 * (centerSite i).val)) % 256
  have h : ((List.finRange 12).all fun r => (List.finRange 48).all fun c =>
      (List.finRange 24).any fun i => val (r,c) i != want i) = true := by
    unfold val want centerSite
    decide +kernel
  intro a
  have hr := (List.all_eq_true.mp h) a.1 (List.mem_finRange _)
  have hc := (List.all_eq_true.mp hr) a.2 (List.mem_finRange _)
  obtain ⟨i,_,hi⟩ := List.any_eq_true.mp hc
  have hi' : val a i ≠ want i := bne_iff_ne.mp hi
  refine ⟨i,?_⟩
  simpa only [val, want, Symmetry.act, literal03, target_literal] using hi'

theorem fiber_outside (s : State) (hs : centers s target) : ¬ orbit03 s := by
  rintro ⟨a,ha⟩
  obtain ⟨i,hi⟩ := mismatch a
  apply hi
  rw [ha]
  apply hs
  change 36 ≤ (Fin.ofNat 60 (36 + i.val)).val
  have := i.isLt
  simp only [Fin.val_ofNat]
  omega

#print axioms fiber_outside
#print axioms target_scope
#print axioms fiber_scope
end Fto.Construct23.Fiber12Scope
