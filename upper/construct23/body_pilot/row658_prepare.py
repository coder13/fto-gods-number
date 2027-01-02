"""Freeze unresolved indexed representatives for a bounded row-658 closure."""
import gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import corner_tree
from finalize import canonical

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    out=HERE/'row658';out.mkdir(exist_ok=True)
    index=ROOT/'lower/h200/results/global-return-gaps.tsv'
    rows=[l.split() for l in index.read_text().splitlines()]
    r=658; body=bytes.fromhex(rows[r][0]); gaps=set(map(int,rows[r][3:]))
    hits={}
    for p in sorted(HERE.parent.glob('*.tsv')):
        if p.name.startswith('round') and p.name.removeprefix('round').removesuffix('_hits.tsv').isdigit() and int(p.name.removeprefix('round').removesuffix('_hits.tsv')) >= 52:continue
        if p.name not in ('wave_direct.tsv','wave_gaps.tsv','extend_gaps.tsv') and not p.name.endswith('_hits.tsv'):continue
        for l in p.open():
            a=l.split()
            if int(a[0])==r:
                i=int(a[1]);assert i in gaps;hits[i]=p.name
    assert len(gaps)==67 and len(hits)==15
    corners=sorted(corner_tree())
    pending=sorted(gaps-hits.keys())
    states={i:corners[i]+body for i in pending}
    assert len({canonical(s) for s in states.values()})==len(states)
    raw=''.join(f'{sha(s)}\t{s.hex()}\n' for s in states.values())
    (out/'targets.tsv').write_text(raw)
    (out/'manifest.json').write_text(json.dumps(dict(row=r,body=body.hex(),index_sha256=sha(index.read_bytes()),
        targets_sha256=sha(raw.encode()),pending=pending,prior_hits=hits,
        scope='Canonical indexed gaps after listed local hits; other coverage may exist.'),indent=2)+'\n')
    print('frozen',len(states),'pending; prior hits',len(hits))
if __name__=='__main__':main()
