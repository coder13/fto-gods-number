"""Emit the native model snapshot as Lean. Usage: python3 embed_model.py model.txt"""
import hashlib
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_bytes()
lines = raw.decode().splitlines()
rows = [bytes.fromhex(s) for s in lines[:17]]
assert len(rows) == 17 and all(len(r) == 60 for r in rows)
print('import Family215')
print('/- Native model.txt SHA256: ' + hashlib.sha256(raw).hexdigest() + ' -/')
print('namespace Fto.Construct23.Family215Native')
print('open Fto Fto.Construct23.Family215')
print('def nativeMove (m : Move) : Nat :=')
print('  ([' + ', '.join('0x'+r[::-1].hex() for r in rows[:16]) + '] : List Nat).getD m.val 0')
print('def nativeSolved : Nat := 0x' + rows[16][::-1].hex())
print('def nativeSrc (m : Move) (i : Site) := Fin.ofNat 60 (readSite (nativeMove m) i)')
print('theorem source_agrees : ∀ m i, nativeSrc m i = src m i := by decide +kernel')
print('theorem bytes_agree : ∀ m i, readSite (nativeMove m) i = (src m i).val := by decide +kernel')
print('def nativeStep (s : State) (m : Move) : State := fun i => s (nativeSrc m i)')
print('def nativeRun (s : State) (w : List Move) := w.foldl nativeStep s')
print('theorem run_agrees (s : State) (w : List Move) : nativeRun s w = run s w := by')
print('  induction w generalizing s with')
print('  | nil => rfl')
print('  | cons m w ih =>')
print('    have h : nativeStep s m = step s m := funext (fun i => congrArg s (source_agrees m i))')
print('    exact (ih (nativeStep s m)).trans (congrArg (fun t => run t w) h)')
print('theorem solved_agrees : ∀ i, readSite nativeSolved i = solved i := by decide +kernel')
print('#print axioms source_agrees')
print('end Fto.Construct23.Family215Native')
