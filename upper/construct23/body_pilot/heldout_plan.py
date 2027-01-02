"""Predeclare one blind held-out transfer without running it."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import body_actions
from neighbor_transfer import body_image
from neighbor_seeds import ACTIONS
from model import play
def sha(s):return hashlib.sha256(s).hexdigest()
def main():
    roster=json.loads((HERE/'heldout82-roster.json').read_text())
    bundle=HERE.parent/'residual23/local-bundle-manifest.json'
    assert sha(bundle.read_bytes())==roster['bundle_manifest_sha256']
    rows=roster['records'];assert len(rows)==82
    parent=min(rows,key=lambda r:sha(b'blind-parent-v1:'+bytes.fromhex(r['body'])))
    body=bytes.fromhex(parent['body'])
    excluded={body_actions(body)[0]}
    for p in [HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]:
        b=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        excluded.add(body_actions(b)[0])
    options={}
    for m in range(16):
        b=play(bytes(24)+body,(m,))[24:]
        key=min(body_image(b,p,c) for p,c in ACTIONS)
        if key not in excluded:
            options[key]=min(options.get(key,(m,b)),(m,b))
    key=min(options,key=lambda b:sha(b'blind-neighbor-v1:'+b))
    move,target=options[key]
    meta=json.loads(bundle.read_text())[str(parent['row'])]
    assert meta['body']==parent['body'] and meta['rows']==11520 and meta['max_length']<=23
    assert meta['ledger_sha256']==parent['ledger_sha256'] and meta['lean_sha256']==parent['lean_sha256']
    print(json.dumps(dict(parent=parent,selection='min SHA256(blind-parent-v1: || body) over frozen 82',
      target_body=target.hex(),target_move=move,
      target_selection='min SHA256(blind-neighbor-v1: || canonical body) over one-turn neighbors, excluding parent and four prior target body orbits',
      planned_method='Use the existing full parent ledger; same charged incoming-turn and prefix-ball-depth-5 transfer. Check native, geometric and Lean replay.',
      source_generation='Pre-existing certificate; no new direct solve. Historical generation time is unmeasured in this experiment. Measure source decode/replay and transfer/Lean time separately.',
      scope='Predeclared only. No transfer run or coverage measured.'),indent=2))
if __name__=='__main__':main()
