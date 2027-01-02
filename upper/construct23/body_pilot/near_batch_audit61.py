"""Reconcile batch 53 against frozen full-state ownership and indexed receipts."""
import gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];TOP=HERE.parent;P=HERE/'near-batch61'
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    m=json.loads((P/'manifest.json').read_text())
    index=ROOT/'lower/h200/results/global-return-gaps.tsv'
    assert sha(index.read_bytes())==m['index_sha256']
    rows=[l.split() for l in index.read_text().splitlines()]
    corners=sorted(corner_tree());wanted={r['row']:r for r in m['rows']}
    receipts={}
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        for l in f.open():
            a=l.split();r,i=map(int,a[:2])
            if r not in wanted:continue
            s=corners[i]+bytes.fromhex(rows[r][0]);w=tuple(int(c,16) for c in a[2])
            assert len(w)<=23 and play(s,w) in frames
            check(s,w);receipts[r,i]=w
    residual=TOP/'residual23'
    local={bytes.fromhex(l) for l in gzip.decompress((residual/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    panels={canonical(bytes.fromhex(l.split()[1])) for n in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv')
            for l in (residual/n).read_text().splitlines()}
    glob=set(json.loads(gzip.decompress((residual/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    complete=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        complete.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    keys=set();weight=0;details=[]
    for r,rec in sorted(wanted.items()):
        b=bytes.fromhex(rows[r][0]);g=set(map(int,rows[r][3:]));new=set(rec['pending'])
        assert b.hex()==rec['body'] and body_actions(b)[0] not in complete
        assert all((r,i) in receipts for i in g) and new<=g
        stabilizer=[(p,c) for p,c in ACTIONS if bytes(c[b[j-24]] for j in p[24:])==b]
        w=0
        for i in new:
            k=canonical(corners[i]+b);assert k not in keys;keys.add(k)
            w+=len({transform(corners[i]+b,p,c)[:24] for p,c in stabilizer})
        weight+=w
        details.append(dict(row=r,indexed=len(g),new=len(new),stabilizer=len(stabilizer),new_oriented=w))
    result=dict(families=len(details),new_indexed=len(keys),new_fixed_body_oriented=weight,
        frozen_local_overlap=len(keys&local),frozen_panel_overlap=len(keys&panels),
        frozen_global_overlap=sum(sha(k) in glob for k in keys),details=details,
        scope='All indexed witnesses replayed in both models. Frozen inventories only. Whole-family coverage relies on existing non-gap coverage and index completeness.')
    (P/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
