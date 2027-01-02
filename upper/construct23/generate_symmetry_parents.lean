import Fto.Symmetry
open Fto
def number (a : Symmetry.Index) := a.1.val * 48 + a.2.val
def index (n : Nat) : Symmetry.Index := (Fin.ofNat 12 (n / 48), Fin.ofNat 48 (n % 48))
def main : IO Unit := do
  let mut queue := #[0]
  let mut seen := Array.replicate 576 (none : Option (Nat × Nat × Nat))
  seen := seen.set! 0 (some (0,0,0))
  let mut p := 0
  while p < queue.size do
    let a := index queue[p]!
    let rank := (seen[number a]!.get!).2.2
    for k in [:6] do
      let b := number (Symmetry.next a (Fin.ofNat 6 k))
      if seen[b]!.isNone then
        seen := seen.set! b (some (number a,k,rank+1))
        queue := queue.push b
    p := p+1
  if queue.size != 576 then throw (IO.userError "Incomplete index traversal")
  let data := String.intercalate ", " (seen.toList.map fun (v : Option (Nat × Nat × Nat)) =>
    let (p,k,d) := v.get!
    s!"({p},{k},{d})")
  IO.print data
