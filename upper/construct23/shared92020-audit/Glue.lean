import FixedBodyCriterion
import Shared92020Masks
namespace Fto.Construct23.Shared92020Glue
open Fto Fto.Construct23.FixedBodyCriterion Fto.Construct23.Shared92020Masks
set_option maxHeartbeats 100000000
def body0 : State := readSite 0x28272b2a2728242629282b2a2b272a2525242929252624261d202322211f1e1c1a1b1918000000000000000000000000000000000000000000000000
theorem residual0 (bs : List (RangeBatch body0 23))
    (shape : rangeShape bs = plan0) :
    (∀ i : Fin 11520, i.val ∈ holes0 → legal (Fibre.join body0 (Fibre.corner i)) →
       within (Fibre.join body0 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body0 → within s 23 := by
  apply plannedCriterion body0 bs holes0
  intro i
  have hit : (mask0).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned0 i.val
  rw [← partition0 i]
  cases h : (mask0).testBit i.val <;> simp_all
def body1 : State := readSite 0x28272b2a2728292925282b2a2b272a2629262424252426251d202322211f1e1c1a1b1918000000000000000000000000000000000000000000000000
theorem residual1 (bs : List (RangeBatch body1 23))
    (shape : rangeShape bs = plan1) :
    (∀ i : Fin 11520, i.val ∈ holes1 → legal (Fibre.join body1 (Fibre.corner i)) →
       within (Fibre.join body1 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body1 → within s 23 := by
  apply plannedCriterion body1 bs holes1
  intro i
  have hit : (mask1).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned1 i.val
  rw [← partition1 i]
  cases h : (mask1).testBit i.val <;> simp_all
def body2 : State := readSite 0x28272b2a2728252526282b2a2b272a2926262524292924241d202322211f1e1c1a1b1918000000000000000000000000000000000000000000000000
theorem residual2 (bs : List (RangeBatch body2 23))
    (shape : rangeShape bs = plan2) :
    (∀ i : Fin 11520, i.val ∈ holes2 → legal (Fibre.join body2 (Fibre.corner i)) →
       within (Fibre.join body2 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body2 → within s 23 := by
  apply plannedCriterion body2 bs holes2
  intro i
  have hit : (mask2).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned2 i.val
  rw [← partition2 i]
  cases h : (mask2).testBit i.val <;> simp_all
def body3 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918000000000000000000000000000000000000000000000000
theorem residual3 (bs : List (RangeBatch body3 23))
    (shape : rangeShape bs = plan3) :
    (∀ i : Fin 11520, i.val ∈ holes3 → legal (Fibre.join body3 (Fibre.corner i)) →
       within (Fibre.join body3 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body3 → within s 23 := by
  apply plannedCriterion body3 bs holes3
  intro i
  have hit : (mask3).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned3 i.val
  rw [← partition3 i]
  cases h : (mask3).testBit i.val <;> simp_all
def body4 : State := readSite 0x2b2b2a2728272425242a2828272b2a252926262926292524221f2019231b211c1d1e1a18000000000000000000000000000000000000000000000000
theorem residual4 (bs : List (RangeBatch body4 23))
    (shape : rangeShape bs = plan4) :
    (∀ i : Fin 11520, i.val ∈ holes4 → legal (Fibre.join body4 (Fibre.corner i)) →
       within (Fibre.join body4 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body4 → within s 23 := by
  apply plannedCriterion body4 bs holes4
  intro i
  have hit : (mask4).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned4 i.val
  rw [← partition4 i]
  cases h : (mask4).testBit i.val <;> simp_all
def body5 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18000000000000000000000000000000000000000000000000
theorem residual5 (bs : List (RangeBatch body5 23))
    (shape : rangeShape bs = plan5) :
    (∀ i : Fin 11520, i.val ∈ holes5 → legal (Fibre.join body5 (Fibre.corner i)) →
       within (Fibre.join body5 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body5 → within s 23 := by
  apply plannedCriterion body5 bs holes5
  intro i
  have hit : (mask5).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned5 i.val
  rw [← partition5 i]
  cases h : (mask5).testBit i.val <;> simp_all
def body6 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18000000000000000000000000000000000000000000000000
theorem residual6 (bs : List (RangeBatch body6 23))
    (shape : rangeShape bs = plan6) :
    (∀ i : Fin 11520, i.val ∈ holes6 → legal (Fibre.join body6 (Fibre.corner i)) →
       within (Fibre.join body6 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body6 → within s 23 := by
  apply plannedCriterion body6 bs holes6
  intro i
  have hit : (mask6).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned6 i.val
  rw [← partition6 i]
  cases h : (mask6).testBit i.val <;> simp_all
def body7 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18000000000000000000000000000000000000000000000000
theorem residual7 (bs : List (RangeBatch body7 23))
    (shape : rangeShape bs = plan7) :
    (∀ i : Fin 11520, i.val ∈ holes7 → legal (Fibre.join body7 (Fibre.corner i)) →
       within (Fibre.join body7 (Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fibre.sameBase s body7 → within s 23 := by
  apply plannedCriterion body7 bs holes7
  intro i
  have hit : (mask7).testBit i.val = true ↔ rangeHit bs i := by
    rw [rangeHit_shape, shape]
    exact planned7 i.val
  rw [← partition7 i]
  cases h : (mask7).testBit i.val <;> simp_all
#print axioms residual0
end Fto.Construct23.Shared92020Glue
