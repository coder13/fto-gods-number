"""Measure true novelty of the partial target against the indexed gap census."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import corner_tree
from neighbor_seeds import ACTIONS
from extend_gaps import transform

def main():
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    b=bytes.fromhex(json.loads((HERE/'original-two-target/selection.json').read_text())['selected_body'])
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    matches=[]
    for r,row in enumerate(rows):
        target=bytes.fromhex(row[0])
        for p,c in ACTIONS:
            if transform(corners[0]+b,p,c)[24:]==target:matches.append((r,p,c))
    assert len(matches)==1
    r,p,c=matches[0];gaps=set(map(int,rows[r][3:]))
    old=set()
    for path in HERE.parent.glob('*.tsv'):
        if path.name not in ('wave_direct.tsv','wave_gaps.tsv','extend_gaps.tsv') and not path.name.endswith('_hits.tsv'):continue
        for line in path.open():
            a=line.split()
            if int(a[0])==r:old.add(int(a[1]))
    assert old<=gaps
    def mapped(path):
        return {ci[transform(corners[int(l.split()[0])]+b,p,c)[:24]] for l in path.read_text().splitlines()}
    a=mapped(HERE/'original-two-target/words.tsv')
    extra=mapped(HERE/'original-two-receipts.tsv')
    assert not a&extra
    result=dict(gap_row=r,base_gap_representatives=len(gaps),previous_indexed_hits=len(old),
        partial_lanes=len(a|extra),covered_outside_base_gaps=len((a|extra)-gaps),
        covered_base_gaps=len((a|extra)&gaps),new_indexed_gaps=sorted(((a|extra)&gaps)-old),
        unresolved_base_gaps=sorted(gaps-(a|extra)),unresolved_oriented=11520-len(a|extra),
        scope='Comparison to the pinned global-return gap index and listed local hit files. The partial Lean proof checks its own lanes only.')
    (HERE/'original-two-gap-overlap.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
