"""Emit the 12-state Lean panel from the charged mixed-route receipts."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'lower/h200'))
from model import undo
from global_checker_reverse3_proof import emit

r=json.loads((here/'deep4-mixed.json').read_text())['results']
assert all(x['status']=='within23' for x in r)
pairs=sorted((x['destination'], ''.join(format(m,'x') for m in undo(
    [int(c,16) for c in x['route']]))) for x in r)
assert len({s for s,w in pairs})==len(pairs)
with TemporaryDirectory() as d:
    data=Path(d)/'panel.tsv'
    out=Path(d)/'Panel.lean'
    data.write_text(''.join(s+'\t'+w+'\n' for s,w in pairs))
    emit(data,out)
    (here/'Deep4Panel.lean').write_text(out.read_text().replace('Fto.ReverseThree','Fto.Deep4Panel'))
