"""Emit a two-slice kernel certificate for an existing complete FTO1 ledger.

No search is performed. The input is replayed in the native model to
construct goal lanes; Lean independently checks both slices.
"""
import argparse
import gzip
import hashlib
from pathlib import Path
import sys
import time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import corner_tree, frames, play, require
from run import parse

def pack(xs):
    return '0x'+bytes(xs)[::-1].hex()

def emit(raw):
    lines=raw.decode().splitlines()
    tag,body=lines[0].split()
    require(tag=='FTO1' and len(lines)==11521,'ledger')
    body=bytes.fromhex(body)
    corners=sorted(corner_tree())
    words=[parse(w) for w in lines[1:]]
    require(len(body)==36 and max(map(len,words))<=23,'budget')
    goals=[frames.index(play(c+body,w)) for c,w in zip(corners,words,strict=True)]
    out=[f"""import FixedBodyCriterion
namespace Fto.NeighborHalfTrial
open Fto Fto.Sliced Fto.Fibre Fto.Construct23.FixedBodyCriterion
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
-- Ledger SHA256 {hashlib.sha256(raw).hexdigest()}
def body : State := readSite {pack(bytes(range(24))+body)}
theorem bound : ∀ p, body p < 60 := by decide +kernel
"""]
    for half in range(2):
        lo=half*5760
        cols=zip(*(bytes(w).ljust(23,b'\xff') for w in words[lo:lo+5760]))
        out.append(f'def b{half} : Batch := ⟨5760, startsN body {lo} 5760, {pack(goals[lo:lo+5760])}, [')
        out.append(',\n'.join(pack(c) for c in cols)+']⟩\n')
        out.append(f'theorem valid{half} : good b{half} = true := by decide +kernel\n')
    out.append("""
theorem slice (o : Nat) (b : Batch) (hc : b.count = 5760)
    (hs : b.start = startsN body o 5760) (hg : good b = true)
    (hl : b.words.length ≤ 23) (j : Fin 5760) (hi : o+j.val < 11520) :
    within (join body (corner ⟨o+j.val,hi⟩)) 23 := by
  have h := laneCovered (b := b) (n := 23) ⟨hg,hl⟩ (⟨j.val, by omega⟩ : Fin b.count)
  rw [hs, startsN_lane body (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) o 5760 j hi] at h
  exact h

theorem all (i : Fin 11520) : within (join body (corner i)) 23 := by
  by_cases h : i.val < 5760
  · let j : Fin 5760 := ⟨i.val,h⟩
    have ht := slice 0 b0 rfl rfl valid0 (by decide) j (by dsimp [j]; omega)
    have he : (⟨0+j.val, by dsimp [j]; omega⟩ : Fin 11520) = i := Fin.ext (by dsimp [j]; omega)
    rwa [he] at ht
  · let j : Fin 5760 := ⟨i.val-5760, by have := i.isLt; omega⟩
    have ht := slice 5760 b1 rfl rfl valid1 (by decide) j (by dsimp [j]; have := i.isLt; omega)
    have he : (⟨5760+j.val, by dsimp [j]; have := i.isLt; omega⟩ : Fin 11520) = i :=
      Fin.ext (by dsimp [j]; omega)
    rwa [he] at ht

theorem covered {s : State} (hs : legal s) (hb : sameBase s body) : within s 23 :=
  Fto.FamilyCertificate.family body bound all hs hb
#print axioms covered
end Fto.NeighborHalfTrial
""")
    return ''.join(out).encode()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    t=time.perf_counter()
    raw=gzip.decompress(a.ledger.read_bytes()) if a.ledger.suffix=='.gz' else a.ledger.read_bytes()
    src=emit(raw)
    a.output.write_bytes(src)
    print(f'ledger_sha256={hashlib.sha256(raw).hexdigest()} source_sha256={hashlib.sha256(src).hexdigest()} generation_s={time.perf_counter()-t:.3f}')
