"""Remove previously published fixed-frame receipts from a propagation pass."""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree

def main(n,prior_rounds):
    b=HERE/f'near-wave{n}'
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree())
    prior={hashlib.sha256(corners[int(i)]+bytes.fromhex(rows[int(r)][0])).hexdigest()
           for n0 in prior_rounds for r,i,w in
           (l.split() for l in (TOP/f'round{n0}_hits.tsv').read_text().splitlines())}
    words=dict(l.split() for l in (b/'prefill-indexed.tsv').read_text().splitlines())
    new={k:v for k,v in words.items() if k not in prior}
    (b/'prefill.tsv').write_text(''.join(f'{k}\t{v}\n' for k,v in sorted(new.items())))
    (b/'dedup.json').write_text(json.dumps(dict(source_words=len(words),prior_overlap=len(words.keys()&prior),
        additional=len(new),excluded_rounds=prior_rounds,scope='Exact fixed-frame states.'),indent=2)+'\n')
if __name__=='__main__':main(int(sys.argv[1]),list(map(int,sys.argv[2:])))
