"""Generate one packed kernel replay of the sorted concrete targets."""
from model import frames,play,require
from pathlib import Path
import sys

def packed(x):return '0x'+bytes(x)[::-1].hex()
def emit(path,out):
    states=[];goals=[];ws=[]
    for l in Path(path).read_text().splitlines():
        raw,m=l.split()
        s=bytes.fromhex(raw)
        w=bytes(int(c,16) for c in m)
        require(len(w)<=23 and len(s)==60 and max(s)<60,'lane bounds')
        states.append(s)
        goals.append(frames.index(play(s,w)))
        ws.append(w.ljust(23,b'\xff'))
    require(states==sorted(set(states)) and len(states)>0,'unique')
    rows='\n'.join(f'  | {i} => {packed(v)}' for i,v in enumerate(zip(*states)))
    moves=',\n'.join(map(packed,zip(*ws)))
    Path(out).write_text(f"""import Fto.Sliced
namespace Fto.ReverseThree
open Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def cells : Rows
{rows}
  | _ => 0
def batch : Batch := ⟨{len(states)}, cells, {packed(goals)}, [{moves}]⟩
theorem valid : good batch = true := by decide +kernel
theorem covered (i : Fin {len(states)}) : within (lane cells i.val) 23 := by
  have h := valid
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound batch h.2 i) (by decide)
#print axioms covered
end Fto.ReverseThree
""")
if __name__=='__main__':emit(*sys.argv[1:])
