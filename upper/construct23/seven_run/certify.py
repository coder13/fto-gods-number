"""Replay the matched baseline and emit a Lean certificate for 7+-run words."""
import hashlib,sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(HERE.parents[2]/'lower/h200')]
from model import play,frames
from extend23 import check
from short_receipts import ROOT
sys.path.insert(0,str(ROOT/'upper'))
from sliced import batch
from edge_first import runs

def generate():
    targets=dict(l.split() for l in (HERE/'panel-v1/targets.tsv').read_text().splitlines())
    words=dict(l.split() for l in (HERE/'edge-first-v1/baseline-3s.tsv').read_text().splitlines())
    assert words.keys()<=targets.keys()
    records=[];selected=[]
    for k,w in sorted(words.items()):
        s=bytes.fromhex(targets[k]);v=tuple(int(c,16) for c in w)
        assert hashlib.sha256(s).hexdigest()==k and len(v)<=23 and play(s,v) in frames
        check(s,v)
        if runs(v)<7:continue
        records.append((int.from_bytes(s,'little'),v,frames.index(play(s,v))))
        selected.append(k)
    out=StringIO()
    with redirect_stdout(out):
        print('''import Fto.Sliced
namespace Fto.Sliced.SevenRunPanel
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192''')
        batch(records,'panel')
        print(f'theorem count : panel.count = {len(records)} := by decide +kernel')
        print('''theorem within23 (i : Fin panel.count) : within (lane panel.start i.val) 23 := by
  have h := panelChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound panel h.2 i) (by decide +kernel)
end Fto.Sliced.SevenRunPanel
#print axioms Fto.Sliced.SevenRunPanel.within23''')
    return out.getvalue(),selected
if __name__=='__main__':
    src,ids=generate();p=HERE/'SevenRunPanel.lean';q=HERE/'seven-run-ids.tsv'
    if '--write' in sys.argv:
        p.write_text(src);q.write_text(''.join(k+'\n' for k in ids))
    assert p.read_text()==src and q.read_text().splitlines()==ids
    print('checked',len(ids),'seven-or-more-run witnesses')
