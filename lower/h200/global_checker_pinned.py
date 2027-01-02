"""Compare all pinned ranks from Lean with 576 native actions. Set LEAN_PATH first."""
import ast
import os
import subprocess
import tempfile
from pathlib import Path
from model import ROOT, group_actions, play, solved

samples = ['', '1', '3138dbd6fb', '9a058203cd06c3921c7637']
actions = list(group_actions())
assert len(actions) == 576
with tempfile.TemporaryDirectory() as tmp:
    source = Path(tmp) / 'PinnedControl.lean'
    source.write_text("""import Fto.Lower.PinnedMass
open Fto Fto.Lower Fto.Lower.PinnedSymmetry
def pinnedControl (w : List Move) :=
  let s : LegalCoordinates.Position := ⟨run solved w,⟨w,rfl⟩⟩
  ((orbit s).length, key s, keys s)
""" + ''.join(f'#eval pinnedControl {[int(c,16) for c in w]}\n' for w in samples))
    result = subprocess.run([os.getenv('LEAN_BIN','lean'),str(source)],
                                     cwd=ROOT/'lean',text=True,capture_output=True)
    if result.returncode: raise ValueError(result.stdout, result.stderr)
    result=result.stdout
rows = ast.literal_eval('[' + result.strip().replace(')\n(', '),(') + ']')
for w, (mass, least, ranks) in zip(samples,rows,strict=True):
    s = play(solved,[int(c,16) for c in w])
    images = [bytes(c[s[i]] for i in p) for p,c in actions]
    pins = [x for x in images if x[24] == 24]
    def rank(x):
        return sum(v * 60**(59-i) for i,v in enumerate(x[24:]+x[:24]))
    assert sorted(ranks) == sorted(map(rank,pins))
    assert least == min(ranks)
    assert mass == len(set(images)) == 12*len(set(pins))
    print(w or 'solved',len(set(pins)),mass)
