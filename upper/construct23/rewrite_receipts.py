"""Audit and emit Lean witnesses for the frozen rewrite-target positives."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE/'residual23'),str(HERE),str(ROOT/'lower/h200')]
from model import frames,play,undo,corner_tree
from extend23 import check
from finalize import canonical,body_actions
from universal_corners import word,fmt

p=argparse.ArgumentParser()
p.add_argument('--output',type=Path,required=True)
p.add_argument('--long',action='store_true')
a=p.parse_args()
panel=HERE/'symbolic-targets'
targets={k:bytes.fromhex(v) for k,v in (l.split() for l in (panel/'targets.tsv').read_text().splitlines())}
source=panel/('long/solutions.tsv' if a.long else 'rewrite/solutions.tsv')
solutions={k:word(w) for k,w,*_ in (l.split() for l in source.read_text().splitlines())}
if a.long:
    prior={l.split()[0] for l in (panel/'rewrite/solutions.tsv').read_text().splitlines()}
    solutions={k:w for k,w in solutions.items() if k not in prior}
keys={canonical(targets[k]):k for k in solutions}
assert len(keys)==len(solutions)
for k,w in solutions.items(): check(targets[k],w)
bodies={s[24:] for s in keys}
rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
corners=sorted(corner_tree())
canonical_bodies={body_actions(bytes.fromhex(r[0]))[0] for r in rows}
wanted={body_actions(b)[0] for b in bodies}
rowids={i for i,r in enumerate(rows) if body_actions(bytes.fromhex(r[0]))[0] in wanted}
files=[HERE/'wave_direct.tsv',HERE/'wave_gaps.tsv',HERE/'extend_gaps.tsv']+list(HERE.glob('*_hits.tsv'))
overlap={}
for f in files:
    for line in f.read_text().splitlines():
        row,idx,w=line.split()
        if int(row) not in rowids:continue
        s=corners[int(idx)]+bytes.fromhex(rows[int(row)][0])
        k=keys.get(canonical(s))
        if k:overlap.setdefault(k,[]).append(f.name)
for line in (HERE/'repair_words.tsv').read_text().splitlines():
    raw,w=line.split()
    s=bytes.fromhex(raw)
    if body_actions(s[24:])[0] in wanted:
        k=keys.get(canonical(s))
        if k:overlap.setdefault(k,[]).append('repair_words.tsv')
a.output.mkdir(parents=True,exist_ok=False)
report=dict(targets=len(solutions),named_indexed_overlaps=overlap,
            lengths={k:len(w) for k,w in solutions.items()},
            scope='Native and geometric replay; named indexed hit files and repair words only. Other historical partial inventories are not fully reconciled.')
(a.output/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
s='''import Fto.Model

/-! Full-state witnesses from the frozen rewrite target panel. -/
namespace Fto.Construct23.RewriteReceipts
set_option maxHeartbeats 0
'''
for i,(key,w) in enumerate(sorted(solutions.items())):
    state=targets[key]; goalstate=play(state,w); frame=frames.index(goalstate)
    s+=f'''
def target{i} : State := fun j => [{", ".join(map(str,state))}].getD j.val 0

theorem receipt{i} : within target{i} 23 := by
  refine ⟨[{", ".join(map(str,w))}], by decide, ?_⟩
  refine ⟨{frame}, ?_⟩
  have h : ∀ j : Site, run target{i} [{", ".join(map(str,w))}] j =
      solved (Fin.ofNat 60 (readSite (frameRow {frame}) j)) := by
    decide +kernel
  exact funext h
'''
s+='\n#print axioms receipt0\nend Fto.Construct23.RewriteReceipts\n'
if a.long:
    s=s.replace('RewriteReceipts','LongRewriteReceipts')
(a.output/'RewriteReceipts.lean').write_text(s)
print(json.dumps(report))
