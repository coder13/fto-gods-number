"""Prototype packed orbit replay for a fixed-body FTO1 ledger.

python3 -B lower/h200/emit_orbit_batch.py lower/h200/results/six-body33/ledger.txt.gz > /tmp/BodyOrbit.lean
Build Fto.Lower.OrbitBatch before checking the emitted Lean source.
"""
import argparse
import gzip
import hashlib
from pathlib import Path
import re
import sys
from model import corner_tree, frames, group_actions, play, require, solved, step
from run import parse

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'upper'))
from corner_network import route


def actions(body):
    raw = (ROOT / 'lean/Fto/Symmetry.lean').read_text()
    a = [(bytes.fromhex(p)[::-1], bytes.fromhex(c)[::-1]) for p, c in
         re.findall('⟨0x([0-9a-f]+), 0x([0-9a-f]+),', raw)]
    require(len(a)==60, 'symmetry layout')
    index = {(step(q,p),c):(i,j) for i,(p,_) in enumerate(a[:12])
             for j,(q,c) in enumerate(a[12:])}
    require(set(index)==set(group_actions()), 'symmetry table')
    return [(p,c,index[p,c]) for p,c in index if step(c,step(solved[:24]+body,p[24:]))==body]


def plan(perm):
    require(len(perm)==11520 and len(set(perm))==11520 and max(perm)<16384, 'permutation')
    perm += sorted(set(range(16384))-set(perm))
    masks = []
    lanes = list(range(16384))
    for d, low in route(perm):
        bits = bytearray(16384)
        for i in low:
            bits[i]=1
            lanes[i],lanes[i+d] = lanes[i+d],lanes[i]
        masks.append((d,int.from_bytes(bits,'little')))
    require(lanes==perm,'route')
    stages=[]
    for i in range(0,len(masks),8):
        chunk=masks[i:i+8]
        merged=sum(m<<j for j,(_,m) in enumerate(chunk))
        name=f'm{i}'
        print(f'private def {name} : Nat := {hex(merged)}')
        for j,(d,_) in enumerate(chunk):
            stages.append(f'({d}, ({name} >>> {j}) &&& ones 16384)')
    print('def networkPlan : List Stage := ['+',\n  '.join(reversed(stages))+']')


def packed(row):
    return '0x'+bytes(row)[::-1].hex()


def emit(data):
    header,*lines=gzip.decompress(data).decode().splitlines()
    body=bytes.fromhex(header.removeprefix('FTO1 '))
    require(len(body)==36 and len(lines)==11520,'ledger dimensions')
    cs=sorted(corner_tree())
    acts=actions(body)
    def move(x,p,c):return step(c,step(x,p[:24]))
    reps=[i for i,x in enumerate(cs) if all(x<=move(x,p,c) for p,c,_ in acts)]
    n=len(reps)
    require(n*len(acts)<=16384,'excess padding')
    positions={move(cs[i],p,c):u*n+j for u,(p,c,_) in enumerate(acts) for j,i in enumerate(reps)}
    require(set(positions)==set(cs),'uncovered')
    words=[bytes(parse(lines[i])) for i in reps]
    require(max(map(len,words))<=23,'budget')
    ends=[frames.index(play(cs[i]+body,w)) for i,w in zip(reps,words,strict=True)]
    print(f"""import Fto.Lower.OrbitBatch
-- FTO1 SHA256 {hashlib.sha256(data).hexdigest()}. Only representative words are used.
namespace Fto.Examples.BodyOrbit
open Fibre Sliced Lower.OrbitBatch
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24]+body)}
def acts : List Action := {[g for _,_,g in acts]}
def reps : Rows""")
    for p,col in enumerate(zip(*(cs[i] for i in reps))):
        print(f'  | {p} => {packed(col)}')
    print(f'''  | _ => 0
def batch : Batch := ⟨{n}, starts base {n} reps, {packed(ends)}, [''')
    print(',\n'.join('  '+packed(c) for c in zip(*(w.ljust(23,b'\xff') for w in words)))+']⟩')
    print('theorem valid : good batch = true := by decide +kernel')
    plan([positions[x] for x in cs])
    print(f"""theorem stable : Stable base acts := by unfold Stable; decide +kernel
theorem small : Small {n} reps := by unfold Small; decide +kernel
theorem routed : Routed {n} reps acts networkPlan := by unfold Routed; decide +kernel
theorem complete {{s : State}} (hs : legal s) (hb : sameBase s base) : within s 23 := by
  apply family (by decide +kernel : ∀ p, base p < 60) stable small routed _ hs hb
  have h := valid
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact fun i => replayBound batch h.2 i
#print axioms complete
end Fto.Examples.BodyOrbit""")


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    emit(p.parse_args().ledger.read_bytes())
