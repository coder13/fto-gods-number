"""Emit packed kernel-checkable bounds for propagated canonical targets."""
import argparse
from contextlib import redirect_stdout
import gzip
from io import StringIO
from pathlib import Path
import sys

from extend23 import check
from global_checker_region_neighbors_audit import read_solutions
from model import frames


def generate(folder):
    rows={}
    for label in ('inside','outside'):
        words=read_solutions(gzip.decompress((folder/f'{label}-solutions.tsv.gz').read_bytes()).decode())
        if rows.keys() & words.keys():raise ValueError('duplicate target')
        rows.update(words)
    records=[]
    for _,(state,word) in sorted(rows.items()):
        goal=check(state,word)
        records.append((int.from_bytes(state,'little'),word,frames.index(goal)))
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'upper'))
    from sliced import batch
    out=StringIO()
    with redirect_stdout(out):
        print('''import Fto.Sliced
namespace Fto.Sliced.IndependentNeighbors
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
        print('end Fto.Sliced.IndependentNeighbors')
        for name in names:
            print(f'#print axioms Fto.Sliced.IndependentNeighbors.bound{name[5:]}')
    return out.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('neighbors',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    with a.output.open('x') as f:f.write(generate(a.neighbors))


if __name__=='__main__':main()
