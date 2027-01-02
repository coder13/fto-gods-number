"""Generate packed Lean certificates for a frozen body trial's positive rows."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

from extend23 import check
from global_checker_body_slack_expand import seeds
from global_checker_region_ingest import Region
from model import frames, require

ROOT=Path(__file__).resolve().parents[2]


def generate(region,folder):
    meta,roots=seeds(region,folder)
    return render(roots, 'Body6576Snapshot')


def render(roots, namespace):
    require(namespace.isalnum() and namespace[0].isalpha(), 'namespace')
    records=[]
    for _,(state,word) in sorted(roots.items()):
        goal=check(state,word)
        records.append((int.from_bytes(state,'little'),word,frames.index(goal)))
    sys.path.insert(0,str(ROOT/'upper'))
    from sliced import batch
    out=StringIO()
    with redirect_stdout(out):
        print(f'''import Fto.Sliced
namespace Fto.Sliced.{namespace}
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192''')
        names=[]
        for i in range(0,len(records),16):
            name=f'batch{len(names)}';names.append(name)
            batch(records[i:i+16],name)
            print(f'''theorem bound{name[5:]} (i : Fin {name}.count) :
    within (lane {name}.start i.val) 23 := by
  have h := {name}Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound {name} h.2 i) (by decide +kernel)''')
        print(f'end Fto.Sliced.{namespace}')
        for name in names:
            print(f'#print axioms Fto.Sliced.{namespace}.bound{name[5:]}')
    return out.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('snapshot',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    text=generate(Region(a.region),a.snapshot)
    if a.check:
        require(a.output.read_text()==text,'generated source mismatch')
    else:
        with a.output.open('x') as f:f.write(text)


if __name__=='__main__':main()
