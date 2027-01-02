"""Reconcile certified one-turn bodies with the pinned full-state inventories."""
import gzip,hashlib,json,sys,time
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from model import corner_tree,play,frames
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    start=time.monotonic();prior=HERE.parent/'residual23'
    bank=json.loads((prior/'local-bundle-manifest.json').read_text())
    bodies={body_actions(bytes.fromhex(r['body']))[0] for r in bank.values()}
    for p in [HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]+[HERE/'heldout204',HERE/'multi-parent-run']:
        bodies.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    indexed={bytes.fromhex(l) for l in gzip.decompress((prior/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    panels=set()
    for name in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv'):
        panels.update(canonical(bytes.fromhex(l.split()[1])) for l in (prior/name).read_text().splitlines())
    global_keys=set(json.loads(gzip.decompress((prior/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    seen=set();reports=[];corners=sorted(corner_tree())
    for p in (HERE/'closure-six').glob('[0-5]'):
        bodies.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    for p in (HERE/'two-entry-seven').iterdir():
        if p.is_dir():bodies.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    for folder in sorted((HERE/'two-entry-finished').iterdir()):
        body=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
        key=body_actions(body)[0]
        assert key not in bodies;bodies.add(key)
        manifest=json.loads((folder/'lean/manifest.json').read_text())
        for n,h in manifest.items():
            assert sha(gzip.decompress((folder/'lean'/(n+'.lean.gz')).read_bytes()))==h
        words=dict(l.split() for l in (folder/'words.tsv').read_text().splitlines())
        assert set(map(int,words))==set(range(11520))
        keys=set();global_hits=set()
        for i,c in enumerate(corners):
            s=c+body;w=tuple(int(x,16) for x in words[str(i)]) if words[str(i)]!='-' else ()
            assert len(w)<=23 and play(s,w) in frames
            check(s,w)
            k=canonical(s)
            assert k not in seen
            keys.add(k)
            g=sha(min(transform(s,p,q) for p,q in ACTIONS))
            if g in global_keys:global_hits.add(g)
        seen.update(keys)
        reports.append(dict(body=folder.name,states=len(keys),frozen_index=len(keys&indexed),
            frozen_panels=len(keys&panels),frozen_global=len(global_hits),oriented_positions=11520,lean_hashes=len(manifest)))
    result=dict(bodies=len(reports),distinct_full_state_orbits=len(seen),reports=reports,
        seconds=round(time.monotonic()-start,3),
        scope='Only pinned inventories and earlier local bodies; live external inventories excluded.')
    (HERE/'two-entry-finished/audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
