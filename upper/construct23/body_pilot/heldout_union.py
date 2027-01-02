"""Audit the blind held-out transfer against the four frozen neighbors."""
from pathlib import Path
import gzip, hashlib, json, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import canonical, body_actions
from model import corner_tree, play, frames
from extend23 import check

def main():
    base=HERE/'heldout204'
    body=bytes.fromhex(json.loads((base/'selection.json').read_text())['selected_body'])
    corners=sorted(corner_tree())
    keys=set()
    bodykey=body_actions(body)[0]
    prior=[]
    for folder in [HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]:
        b=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
        assert body_actions(b)[0]!=bodykey
        prior.append(folder.name)
    bundle=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    assert bodykey not in {body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    counts=[]
    for folder in [base,base/'supplement-d4']:
        audit=json.loads((folder/'audit.json').read_text())
        assert audit['lean_compiled']
        for n,h in json.loads((folder/'lean/manifest.json').read_text()).items():
            assert hashlib.sha256(gzip.decompress((folder/'lean'/(n+'.lean.gz')).read_bytes())).hexdigest()==h
        before=len(keys)
        for line in (folder/'words.tsv').read_text().splitlines():
            i,w=line.split(); s=corners[int(i)]+body
            word=tuple(int(c,16) for c in w) if w!='-' else ()
            assert len(word)<=23 and play(s,word) in frames
            check(s,word)
            key=canonical(s)
            assert key not in keys
            keys.add(key)
        assert all(audit[k]==0 for k in ['overlap_frozen_index','overlap_frozen_panels','overlap_frozen_global'])
        counts.append(len(keys)-before)
    d3={int(l.split()[0]) for l in (base/'supplement-d3/words.tsv').read_text().splitlines()}
    d4={int(l.split()[0]) for l in (base/'supplement-d4/words.tsv').read_text().splitlines()}
    assert d3<=d4
    result=dict(blind=counts[0],post_hoc_additional=counts[1],union=len(keys),
        unknown=11520-len(keys),prior_neighbor_body_orbit_overlap=0,
        prior_complete_body_orbit_overlap=0,prior_neighbors=prior,
        frozen_residual_inventory_overlap=0,
        scope='Full-state symmetry orbits. Distinct body orbits imply disjoint full states. Other live inventories excluded.')
    (base/'union-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
