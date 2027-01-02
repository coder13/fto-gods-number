"""Check full-state novelty of the completed geometry-selected body."""
import gzip,hashlib,json,sys,time
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from model import corner_tree,play,frames

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    tick=time.monotonic()
    folder=HERE/'multi-parent-run';prior=HERE.parent/'residual23'
    body=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    manifest=json.loads((folder/'lean/manifest.json').read_text())
    for n,h in manifest.items():
        assert sha(gzip.decompress((folder/'lean'/(n+'.lean.gz')).read_bytes()))==h
    assert any(n=='MultiParentBody' for n in manifest)
    corners=sorted(corner_tree())
    words=dict(l.split() for l in (folder/'words.tsv').read_text().splitlines())
    assert set(map(int,words))==set(range(11520))
    states=[]
    lengths=Counter()
    for i,c in enumerate(corners):
        w=tuple(int(x,16) for x in words[str(i)]) if words[str(i)]!='-' else ()
        s=c+body
        assert len(w)<=23 and play(s,w) in frames
        check(s,w);states.append(s);lengths[len(w)]+=1
    keys={canonical(s) for s in states}
    assert len(keys)==11520
    indexed={bytes.fromhex(l) for l in gzip.decompress((prior/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    panels=set()
    for name in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv'):
        panels.update(canonical(bytes.fromhex(l.split()[1])) for l in (prior/name).read_text().splitlines())
    global_keys=set(json.loads(gzip.decompress((prior/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    bundle=json.loads((prior/'local-bundle-manifest.json').read_text())
    prior_bodies={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    for p in [HERE/'body6576',HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]+[HERE/'heldout204']:
        if p.name=='body6576':continue
        b=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        prior_bodies.add(body_actions(b)[0])
    assert body_actions(body)[0] not in prior_bodies
    overlap_global=sum(sha(min(transform(s,p,c) for p,c in ACTIONS)) in global_keys for s in states)
    result=dict(positions=len(states),distinct_full_state_orbits=len(keys),lengths=dict(sorted(lengths.items())),
        overlap_frozen_index=len(keys&indexed),overlap_frozen_panels=len(keys&panels),
        overlap_frozen_global=overlap_global,overlap_prior_body_orbits=0,
        lean_manifest_hashes_verified=len(manifest),seconds=round(time.monotonic()-tick,3),
        scope='Full-state symmetry orbits against frozen inventories and prior neighbor bodies; live external inventories excluded.')
    (folder/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
