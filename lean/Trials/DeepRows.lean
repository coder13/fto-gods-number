import Fto.RouteInput
import Fto.DeepRows

/- The files are data only. Each containment is checked by the kernel.
   Produce the rows with upper/deep_rows.py as in upper/REPRODUCE.md. -/
namespace Fto.Physical.ProductGraph.BitDownhill.Trial
open RankPlanes
set_option maxHeartbeats 200000000
set_option maxRecDepth 16384
set_option shiftLeft.threshold 10000000

def r0 : Plane :=
  ⟨readRankColumn "../data/upper/bitroute/row0.bin" 0,
   readRankColumn "../data/upper/bitroute/row0.bin" 1,
   readRankColumn "../data/upper/bitroute/row0.bin" 2,
   readRankColumn "../data/upper/bitroute/row0.bin" 3⟩
def r135 : Plane :=
  ⟨readRankColumn "../data/upper/bitroute/row135.bin" 0,
   readRankColumn "../data/upper/bitroute/row135.bin" 1,
   readRankColumn "../data/upper/bitroute/row135.bin" 2,
   readRankColumn "../data/upper/bitroute/row135.bin" 3⟩
def r239 : Plane :=
  ⟨readRankColumn "../data/upper/bitroute/row239.bin" 0,
   readRankColumn "../data/upper/bitroute/row239.bin" 1,
   readRankColumn "../data/upper/bitroute/row239.bin" 2,
   readRankColumn "../data/upper/bitroute/row239.bin" 3⟩
def d0 := readRankColumn "../data/upper/bitroute/done0.bin" 0
def d135 := readRankColumn "../data/upper/bitroute/done135.bin" 0
def d239 := readRankColumn "../data/upper/bitroute/done239.bin" 0

theorem cover0 : covered r0 0 d0 = true := by decide +kernel
theorem cover135 : covered r135 135 d135 = true := by decide +kernel
theorem cover239 : covered r239 239 d239 = true := by decide +kernel

/-- The exception in this row is genuinely absent from the uniform mask. -/
theorem exception239 :
    row 707723398 = 239 ∧ 10 ≤ r239.read (col 707723398).val ∧
    d239.testBit (col 707723398).val = false ∧
    (707723398 : Slot) ∈ rareSlots := by decide +kernel

#print axioms cover0
#print axioms cover135
#print axioms cover239
#print axioms exception239

end Fto.Physical.ProductGraph.BitDownhill.Trial
