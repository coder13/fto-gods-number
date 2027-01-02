"""Check overlap accounting against direct shallow native expansion."""
import os
import subprocess
import tempfile
from pathlib import Path
from model import ROOT, play, solved, group_actions

actions = list(group_actions())
assert len(actions)==576
reps = []
seen = set()
layer = {solved: []}
expected = []
commands = []
for depth in range(4):
    for s, w in layer.items():
        if s in seen:
            continue
        reps.append(w)
        seen.update(bytes(c[s[i]] for i in p) for p,c in actions)
    assert len(seen)%12==0
    expected.append(len(seen)//12)
    commands.append(f'#eval count {reps}')
    if depth < 3:
        layer = {play(s,[i]): w+[i] for s,w in layer.items() for i in range(16)}
commands.append(f'#eval count {reps[::-1]+reps[:4]}')
expected.append(expected[-1])
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'LedgerCheck.lean'
    path.write_text('''import Fto.Lower.RegionLedger
open Fto Fto.Lower.RegionMass
def count (l : List (List Move)) := credit (l.map (fun w => ⟨run solved w,⟨w,rfl⟩⟩))
'''+'\n'.join(commands)+'\n')
    result=subprocess.run([os.getenv('LEAN_BIN','lean'),str(path)],cwd=ROOT/'lean',
                          text=True,capture_output=True)
    if result.returncode:
        raise ValueError(result.stdout,result.stderr)
    counts=list(map(int,result.stdout.split()))
    assert counts==expected,(counts,expected)
    print(len(reps),'representatives, cumulative depths 0..3 then reverse with duplicates',counts)
