import Fto.CentreBlocks.B00
import Fto.CentreBlocks.B01
import Fto.CentreBlocks.B02
import Fto.CentreBlocks.B03
import Fto.CentreBlocks.B04
import Fto.CentreBlocks.B05
import Fto.CentreBlocks.B06
import Fto.CentreBlocks.B07
import Fto.CentreBlocks.B08
import Fto.CentreBlocks.B09
import Fto.CentreBlocks.B10
import Fto.CentreBlocks.B11
import Fto.CentreBlocks.B12
import Fto.CentreBlocks.B13
import Fto.CentreBlocks.B14
import Fto.CentreBlocks.B15
import Fto.CentreBlocks.B16
import Fto.CentreBlocks.B17
import Fto.CentreBlocks.B18
import Fto.CentreBlocks.B19
import Fto.CentreBlocks.B20
import Fto.CentreBlocks.B21

namespace Fto.Physical.ProductGraph.CentreGraph

set_option maxHeartbeats 12000000
set_option maxRecDepth 8192

private theorem allBlocks (k : Fin 22) : block k.val = true := by
  have cases22 : ∀ i : Fin 22, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 ∨ i = 7 ∨ i = 8 ∨ i = 9 ∨ i = 10 ∨ i = 11 ∨ i = 12 ∨ i = 13 ∨ i = 14 ∨ i = 15 ∨ i = 16 ∨ i = 17 ∨ i = 18 ∨ i = 19 ∨ i = 20 ∨ i = 21 := by decide +kernel
  rcases cases22 k with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact b00
  · exact b01
  · exact b02
  · exact b03
  · exact b04
  · exact b05
  · exact b06
  · exact b07
  · exact b08
  · exact b09
  · exact b10
  · exact b11
  · exact b12
  · exact b13
  · exact b14
  · exact b15
  · exact b16
  · exact b17
  · exact b18
  · exact b19
  · exact b20
  · exact b21

private theorem rowCheck (k : Nat) (h : block k = true) :
    ∀ i : Fin 64, ∀ m, check (Fin.ofNat 1396 (64*k+i.val)) m = true := by
  unfold block at h
  exact of_decide_eq_true h

theorem verified (c : C) (m : Move) : check c m = true := by
  let k : Fin 22 := ⟨c.val / 64,by omega⟩
  let i : Fin 64 := ⟨c.val % 64,by omega⟩
  have h := allBlocks k
  have eq : Fin.ofNat 1396 (64*k.val+i.val) = c := by
    apply Fin.ext
    change (64*(c.val/64)+c.val%64)%1396 = c.val
    omega
  have hx := rowCheck _ h i m
  rwa [eq] at hx

theorem checked : CentreChecks state := by
  refine ⟨⟨0,[],start⟩,fun c m => ⟨_,_,sound (verified c m)⟩⟩

end Fto.Physical.ProductGraph.CentreGraph
