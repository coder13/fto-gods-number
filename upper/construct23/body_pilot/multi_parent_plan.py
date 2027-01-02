"""Select a new body by certified-parent adjacency alone, before reading words."""
import hashlib,json,sys
from collections import defaultdict,Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import play
from neighbor_transfer import body_image
from neighbor_seeds import ACTIONS
from finalize import body_actions

def sha(b):return hashlib.sha256(b).hexdigest()
def plan():
    manifest=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    parents={r:bytes.fromhex(v['body']) for r,v in manifest.items()}
    excluded={body_actions(b)[0] for b in parents.values()}
    for p in [HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]+[HERE/'heldout204']:
        excluded.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    adj=defaultdict(set)
    for r,b in parents.items():
        for m in range(16):
            t=play(bytes(24)+b,(m,))[24:]
            key=min(body_image(t,p,c) for p,c in ACTIONS)
            if key not in excluded:adj[key].add(r)
    hist=Counter(map(len,adj.values()))
    best=min(adj,key=lambda b:(-len(adj[b]),sha(b'multi-parent-v1:'+b)))
    result=dict(target_body=best.hex(),parents=sorted(adj[best],key=int),degree=len(adj[best]),
        candidate_bodies=len(adj),degree_histogram=dict(sorted(hist.items())),
        manifest_sha256=sha((HERE.parent/'residual23/local-bundle-manifest.json').read_bytes()),
        selection='Maximum distinct one-turn archived parent orbits; tie by SHA256(multi-parent-v1: || canonical body). No words inspected.')
    return result
if __name__=='__main__':print(json.dumps(plan(),indent=2))
