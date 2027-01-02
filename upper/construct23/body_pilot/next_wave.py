"""Screen one further wave using only the newly certified complete bodies."""
import hashlib,json,sys,time
from pathlib import Path
from collections import defaultdict,Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import play
from neighbor_transfer import simplify_any,body_image
from neighbor_seeds import ACTIONS
from finalize import body_actions

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    tick=time.monotonic()
    bank=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    excluded={body_actions(bytes.fromhex(v['body']))[0] for v in bank.values()}
    sources=[HERE/'multi-parent-run']+sorted((HERE/'closure-six').glob('[0-5]'))
    for p in sources+[HERE/'heldout204']+[HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]:
        excluded.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    candidates=defaultdict(list);success=0
    for p in sources:
        assert (p/'lean-timing.json').exists() and (p/'lean/manifest.json').exists()
        body=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        words=dict(l.split() for l in (p/'words.tsv').read_text().splitlines())
        assert len(words)==11520
        long=[tuple(int(c,16) for c in w) for w in words.values() if w!='-' and len(w)==23]
        for m in range(16):
            if any(simplify_any(m,w) is None for w in long):continue
            success+=1
            t=play(bytes(24)+body,(m,))[24:]
            key=min(body_image(t,a,b) for a,b in ACTIONS)
            if key not in excluded:candidates[key].append((str(p.relative_to(HERE)),m))
    result=dict(sources=len(sources),successful_source_moves=success,new_candidate_body_orbits=len(candidates),
        candidates=[dict(body=b.hex(),sources=candidates[b]) for b in sorted(candidates)],
        seconds=round(time.monotonic()-tick,3),
        scope='Conditional screen of one further wave; no new Lean proof credit.')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
