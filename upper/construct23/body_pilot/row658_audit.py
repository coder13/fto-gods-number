"""Audit row 658 against pinned full-state inventories and replay its 67 hits."""
import gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    top=HERE.parent; folder=HERE/'row658'
    manifest=json.loads((folder/'manifest.json').read_text())
    index=ROOT/'lower/h200/results/global-return-gaps.tsv'
    assert sha(index.read_bytes())==manifest['index_sha256']
    row=index.read_text().splitlines()[658].split()
    body=bytes.fromhex(row[0]); gaps=set(map(int,row[3:]))
    assert body.hex()==manifest['body'] and len(gaps)==67
    corners=sorted(corner_tree()); receipts={}
    for p in sorted(top.glob('*.tsv')):
        if p.name not in ('wave_direct.tsv','wave_gaps.tsv','extend_gaps.tsv') and not p.name.endswith('_hits.tsv'):continue
        for l in p.open():
            r,i,w=l.split()
            if int(r)==658:
                i=int(i);assert i in gaps
                v=tuple(int(c,16) for c in w)
                assert len(v)<=23 and play(corners[i]+body,v) in frames
                check(corners[i]+body,v)
                receipts.setdefault(i,p.name)
    assert set(receipts)==gaps
    new=set(manifest['pending'])
    assert len(new)==52 and set(receipts)-new==set(map(int,manifest['prior_hits']))
    keys={canonical(corners[i]+body) for i in new}
    assert len(keys)==len(new)
    residual=top/'residual23'
    local={bytes.fromhex(l) for l in gzip.decompress((residual/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    global_manifest=json.loads(gzip.decompress((residual/'fresh/target11-manifest.json.gz').read_bytes()))
    glob=set(global_manifest['universe'])
    panels={canonical(bytes.fromhex(l.split()[1])) for name in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv')
            for l in (residual/name).read_text().splitlines()}
    complete=set()
    for path in (ROOT/'lower/h200/results/global-return-completed.tsv',
                 ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        complete.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in path.read_text().splitlines())
    bundle=json.loads((residual/'local-bundle-manifest.json').read_text())
    complete.update(body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values())
    assert body_actions(body)[0] not in complete
    stabilizer=[(p,c) for p,c in ACTIONS if bytes(c[body[j-24]] for j in p[24:])==body]
    weights={i:len({transform(corners[i]+body,p,c)[:24] for p,c in stabilizer}) for i in new}
    result=dict(row=658,indexed_total=67,new_indexed=len(keys),prior_indexed=15,
        frozen_local_overlap=len(keys&local),frozen_panel_overlap=len(keys&panels),
        frozen_global_overlap=sum(sha(s) in glob for s in keys),
        new_fixed_body_oriented_corners=sum(weights.values()),body_stabilizer=len(stabilizer),
        scope='All 67 indexed representatives replayed in both models. New relative to pinned local hits only; external live ledgers not included. The baseline non-gap coverage and index completeness are assumed.')
    (folder/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
