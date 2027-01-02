"""Emit a uniform partition of a complete FTO1 ledger for timing."""
import argparse
import gzip
import hashlib
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import corner_tree, frames, play, require, solved
from run import parse
def pack(xs): return '0x'+bytes(xs)[::-1].hex()
def emit(raw, parts):
    require(parts in (2,4,8), 'unsupported partition')
    lines=raw.decode().splitlines()
    tag,body=lines[0].split()
    require(tag=='FTO1' and len(lines)==11521,'ledger')
    body=bytes.fromhex(body)
    corners=sorted(corner_tree())
    words=[parse(w) for w in lines[1:]]
    require(len(body)==36 and max(map(len,words))<=23,'budget')
    goals=[frames.index(play(c+body,w)) for c,w in zip(corners,words,strict=True)]
    size=11520//parts
    out=[f"""import FixedBodyCriterion
namespace Fto.NeighborSliceTrial
open Fto Fto.Sliced Fto.Fibre Fto.Construct23.FixedBodyCriterion
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
-- Ledger SHA256 {hashlib.sha256(raw).hexdigest()}, {parts} slices
def body : State := readSite {pack(solved[:24]+body)}
theorem bound : ∀ p, body p < 60 := by decide +kernel
"""]
    for j in range(parts):
        lo=j*size; hi=lo+size
        cols=zip(*(bytes(w).ljust(23,b'\xff') for w in words[lo:hi]))
        out.append(f'def b{j} : Batch := ⟨{size}, startsN body {lo} {size}, {pack(goals[lo:hi])}, [')
        out.append(',\n'.join(pack(c) for c in cols)+']⟩\n')
        out.append(f'theorem valid{j} : good b{j} = true := by decide +kernel\n')
    out.append("""
theorem slice (o n : Nat) (b : Batch) (hc : b.count = n)
    (hs : b.start = startsN body o n) (hg : good b = true)
    (hl : b.words.length ≤ 23) (j : Fin n) (hi : o+j.val < 11520) :
    within (join body (corner ⟨o+j.val,hi⟩)) 23 := by
  have h := laneCovered (b := b) (n := 23) ⟨hg,hl⟩ (⟨j.val, by omega⟩ : Fin b.count)
  rw [hs, startsN_lane body (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) o n j hi] at h
  exact h
theorem all (i : Fin 11520) : within (join body (corner i)) 23 := by
""")
    indent='  '
    for j in range(parts):
        lo=j*size; hi=lo+size
        if j < parts-1:
            out.append(f'{indent}by_cases h{j} : i.val < {hi}\n')
            out.append(f'{indent}·\n')
            inner=indent+'  '
        else:
            inner=indent
        out.append(f'{inner}let k : Fin {size} := ⟨i.val-{lo}, by have := i.isLt; omega⟩\n')
        out.append(f'{inner}have ht := slice {lo} {size} b{j} rfl rfl valid{j} (by decide) k (by dsimp [k]; have := i.isLt; omega)\n')
        out.append(f'{inner}have he : (⟨{lo}+k.val, by dsimp [k]; have := i.isLt; omega⟩ : Fin 11520) = i := Fin.ext (by dsimp [k]; omega)\n')
        out.append(f'{inner}rwa [he] at ht\n')
        if j < parts-1:
            out.append(f'{indent}·\n')
            indent += '  '
    out.append("""
theorem covered {s : State} (hs : legal s) (hb : sameBase s body) : within s 23 :=
  Fto.FamilyCertificate.family body bound all hs hb
#print axioms covered
end Fto.NeighborSliceTrial
""")
    return ''.join(out).encode()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path);p.add_argument('parts',type=int)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    raw=gzip.decompress(a.ledger.read_bytes()) if a.ledger.suffix=='.gz' else a.ledger.read_bytes()
    src=emit(raw,a.parts);a.output.write_bytes(src)
    print(hashlib.sha256(src).hexdigest(),len(src))
