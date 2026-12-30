import Lean

/-! Load a binary witness as a closed literal. The caller checks the actual
value with the kernel. This parser contributes no theorem or axiom. -/
namespace Fto.RouteInput
open Lean Meta

private partial def little (b : ByteArray) (s n : Nat) : Nat := Id.run do
  if n ≤ 128 then
    let mut v := 0
    for j in [0:n] do
      v := (v <<< 8) + b[s+n-j-1]!.toNat
    return v
  let k := n/2
  return little b s k + (little b (s+k) (n-k) <<< (8*k))

elab "readEdgeNetwork " file:str : term => do
  let bytes ← IO.FS.readBinFile file.getString
  let width := 524288
  unless bytes.size = 43*(4+width) do throwError "expected 43 stages"
  let mut stages := #[]
  for i in [0:43] do
    let off := i*(4+width)
    let d := mkRawNatLit (little bytes off 4)
    let m := mkRawNatLit (little bytes (off+4) width)
    stages := stages.push (← mkAppM ``Prod.mk #[d,m])
  let ty := mkApp2 (mkConst ``Prod [Level.zero,Level.zero]) (mkConst ``Nat) (mkConst ``Nat)
  mkListLit ty stages.toList

/-- One 2,956,800-bit column from a file containing one or four columns. -/
elab "readRankColumn " file:str index:num : term => do
  let bytes ← IO.FS.readBinFile file.getString
  let width := 369600
  let k := index.getNat
  unless (bytes.size == width || bytes.size == 4*width) && k < bytes.size / width do
    throwError "invalid rank-column file or index"
  return mkRawNatLit (little bytes (k*width) width)

end Fto.RouteInput
