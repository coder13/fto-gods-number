"""Turn one pending row into a Lean start for the depth-23 exclusion."""
import argparse
from pathlib import Path
from emit_lean_family import packed
from extend23 import check
from model import require,play,solved,undo
from run import parse


def emit(line):
    _,side,m,path,state,word=line.split('\t')
    u,x,w=parse(path),bytes.fromhex(state),parse(word)
    require(side in ('start','end') and len(u)==24 and
            parse(m)==[u[0 if side=='start' else -1]],'wrong endpoint')
    require(play(solved,u)==x and w==undo(u) and check(x,w,24)==solved,'wrong path')
    print(f"""import Fto.Lower.Extend23
import Fto.DiameterCertificate
namespace Fto.Examples.Pending
open DiameterCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
def target : State := readSite {packed(x)}
theorem reachable : legal target :=
  legal_by_path target {u} (by decide +kernel)
theorem atMost : within target 24 :=
  within_by_word target {w} 0 24 (by decide +kernel) (by decide +kernel)

-- This implication still needs a proof of the premise for this target.
theorem finish (no : ¬within target 23) :
    within target 24 ∧ ¬within target 23 ∧ ¬upper 23 :=
  ⟨atMost,no,fun up => no (up target reachable)⟩
#print axioms reachable
#print axioms atMost
#print axioms finish
end Fto.Examples.Pending""")


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('queue',type=Path)
    parser.add_argument('index',type=int,help='zero-based pending row')
    args=parser.parse_args()
    lines=args.queue.read_text().splitlines()
    require(0<=args.index<len(lines),'index out of range')
    emit(lines[args.index])
