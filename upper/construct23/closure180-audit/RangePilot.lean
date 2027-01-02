import FixedBodyCriterion
namespace Fto.Construct23.ClosureRangeT0O0N4
open Fto Fto.Sliced Fto.Construct23.FixedBodyCriterion
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def body : State := readSite 0x28272b2a2728242629282b2a2b272a2525242929252624261d202322211f1e1c1a1b1918000000000000000000000000000000000000000000000000
def B : Batch := ⟨4, startsN body 0 4,
  0x00070202, [0x0f020d0d,0x04000f0f,0x06060a05,0x0b02090a,0x07050208,0x03020004,0x08010108,0x0d0d0a09,0x030b0002,0x0800040e,0x0a07030c,0x0f090505,0x0e0d0808,0x030a0a01,0x0f05000d,0x000e090e,0x0c040a0a,0x0f020e0e,0x0b050202,0x00090401,0x0e0a090a,0x0b060208,0x0e0806ff]⟩
theorem valid : good B = true := by decide +kernel
def certificate : RangeBatch body 23 := {
  offset := 0
  batch := B
  valid := ⟨valid, by decide +kernel⟩
  start_eq := rfl
  count_le := by decide
  end_le := by decide
  bound := by intro p; exact Nat.mod_lt _ (by decide)
}
#print axioms certificate
end Fto.Construct23.ClosureRangeT0O0N4
