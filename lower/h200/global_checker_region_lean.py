"""Generate packed Lean bounds for imported region witnesses."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

from extend23 import check
from global_checker_region_import import convert
from global_checker_region_ingest import Region
from model import frames, require


def generate(region,targets,scrambles):
    _,rows=convert(region,targets,scrambles)
    records=[]
    for key,(state,word) in sorted(rows.items()):
        goal=check(state,word)
        records.append((int.from_bytes(state,'little'),word,frames.index(goal)))
    # Reuse the project's packed certificate emitter.
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'upper'))
    from sliced import batch
    out=StringIO()
    with redirect_stdout(out):
        print('''import Fto.Sliced
namespace Fto.Sliced.IndependentRegion64
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192''')
        names=[]
        for i in range(0,len(records),16):
            name=f'batch{i//16}'
            batch(records[i:i+16],name);names.append(name)
            print(f'''theorem bound{i//16} (i : Fin {name}.count) :
    within (lane {name}.start i.val) 23 := by
  have h := {name}Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound {name} h.2 i) (by decide +kernel)''')
        print('end Fto.Sliced.IndependentRegion64')
        for name in names:
            print(f'#print axioms Fto.Sliced.IndependentRegion64.bound{name[5:]}')
    return out.getvalue()


def generate_slack(region,targets,scrambles):
    _,rows=convert(region,targets,scrambles)
    by_length={}
    for key,(state,word) in sorted(rows.items()):
        goal=check(state,word)
        by_length.setdefault(len(word),[]).append(
            (int.from_bytes(state,'little'),word,frames.index(goal)))
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'upper'))
    from sliced import batch
    out=StringIO()
    with redirect_stdout(out):
        print('''import Fto.Sliced
import Fto.Lower.TargetSlack
namespace Fto.Sliced.IndependentRegionSlack
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
open Fto.Lower.TargetSlack''')
        names=[]
        for n,records in sorted(by_length.items()):
            for i in range(0,len(records),16):
                name=f'batch{len(names)}';names.append(name)
                batch(records[i:i+16],name)
                print(f'''theorem bound{name[5:]} (i : Fin {name}.count) :
    within (lane {name}.start i.val) {n} := by
  have h := {name}Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact replayBound {name} h.2 i
theorem extend{name[5:]} (i : Fin {name}.count) (u : List Move)
    (budget : {n} + u.length ≤ 23) :
    within (run (lane {name}.start i.val) u) 23 :=
  Fto.Lower.TargetSlack.ball23 (bound{name[5:]} i) u budget''')
        print('end Fto.Sliced.IndependentRegionSlack')
        for name in names:
            print(f'#print axioms Fto.Sliced.IndependentRegionSlack.extend{name[5:]}')
    return out.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('targets',type=Path)
    p.add_argument('scrambles',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--slack',action='store_true')
    a=p.parse_args()
    text=(generate_slack if a.slack else generate)(Region(a.region),a.targets,a.scrambles)
    with a.output.open('x') as f:f.write(text)


if __name__=='__main__':main()
